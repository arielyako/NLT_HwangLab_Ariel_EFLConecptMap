from cmFunction import configFile
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response, current_app
from MySQLdb._exceptions import OperationalError
from cmFunction.commonFunction import fetchToDict, imageDataHandling, errorHandler
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import os
from werkzeug.utils import secure_filename
import datetime
from PIL import Image
from tqdm import tqdm
import jsons
import json
import uuid

rootFolder=configFile.fileStorageConfig["rootFolder"]

def _updateStatus(cur,albumID,minPhotos=configFile.experimentalConfig['minPhoto']): #TODO: this function need to be changed to accomodate status change on upload and delete
    cur.execute(f"update cmalbum set status=CASE WHEN(SELECT COUNT(albumID) FROM cmphoto where cmphoto.albumID=%s)>={minPhotos} THEN 'good' ELSE 'working' END where albumID=%s",(albumID,albumID,))

class cmAlbumClass:
    def __init__(self,**kwargs):
        if "albumID" in kwargs and kwargs["albumID"] is not None:
            self.albumID=kwargs["albumID"]
        elif "activeAlbumID" in session:
            self.albumID=session["activeAlbumID"]
        else:
            self.albumID=None

        self.albumName=None
        self.dateCreated=None
        self.photos={}
        self.minPhotos=configFile.experimentalConfig['minPhoto']
        self.status=None
        self.coverPhoto=configFile.visualConfig['imagePlaceholder']
        self.locked=False

        if torch.cuda.is_available():
            self.device="cuda"
        else:
            self.device="cpu"

        self.model=None
        self.processor=None
    
    def _initializeModel(self):
        # if self.model is None and self.processor is None:
        if "imageCaptionModel" not in current_app.config or "imageProcessor" not in current_app.config:
            current_dir = os.path.dirname(os.path.realpath(__file__))

            # Specify the path to the model
            processorPath = os.path.join(current_dir, '..', 'models', 'blip-image-captioning-large','BlipProcessor')
            modelPath = os.path.join(current_dir, '..', 'models', 'blip-image-captioning-large','BlipForConditionalGeneration')

            with tqdm(total=2, desc="Loading model", ncols=70) as pbar:
                self.processor=BlipProcessor.from_pretrained(processorPath)
                current_app.config["imageProcessor"]=self.processor
                pbar.update(1)
                self.model=BlipForConditionalGeneration.from_pretrained(modelPath).to(self.device)
                current_app.config["imageCaptionModel"]=self.model
                pbar.update(1)
    
    def _browse(self,albumStatus,itemOnly=False):
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"SELECT cmalbum.*, IFNULL(cmphoto.photoDirectory, '') AS photoDirectory FROM `cmalbum` LEFT JOIN `cmphoto` ON cmalbum.albumID = cmphoto.albumID AND cmphoto.cover = 'True' WHERE cmalbum.username = %s AND cmalbum.status IN %s ORDER BY cmalbum.dateCreated DESC;",(session["username"],albumStatus,))
            current_app.config['database'].connection.commit()
            albumList=cur.fetchall()
            albumListContainer=fetchToDict(cur,albumList,outputMany=True)
            cur.close()
            albumList=albumListContainer
            imageDataHandling(albumList)

            self.userAlbumCount=len(albumListContainer)
            
            # return albumList
            if(itemOnly):
                return jsonify(albumList)
            else:
                return jsonify({"items":albumList,"allowAddNew":True,"restrictions":None,"cardType":"album","filters":["albumName"]})
        
        except Exception as e:
            return errorHandler(e)
        

    def _load(self):
        try:
            #fetch album property
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from cmalbum where albumID=%s",(self.albumID,))
            current_app.config['database'].connection.commit()
            album=cur.fetchall()
            album=fetchToDict(cur,album,outputMany=False)
            cur.close()

            #fetch photos from database
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from cmphoto where albumID=%s",(self.albumID,))
            current_app.config['database'].connection.commit()
            photoList=cur.fetchall()
            photoList=fetchToDict(cur,photoList,outputMany=True)
            cur.close()

            #fill object properties
            self.albumName=album['albumName']
            self.status=album['status']
            self.locked=album['locked']

            #create photo objects from this
            self.photos={}
            for photo in photoList:
                self.photos[photo['photoID']]=cmPhotoClass(photo['photoID'],photo['photoDescription_byModel'],photo['photoDescription_byStudent'],photo['photoDirectory'],photo['cover'])
                if photo['cover']=="True":
                    self.coverPhoto="/cmphotos/"+photo['photoDirectory']
            

            return jsonify(jsons.dump(self))

        except Exception as e:
            return errorHandler(e)

            
    
    def _new(self):
        self.status="working"
        #insert new album instance
        try:
            albumName=f"my album"
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"insert into cmalbum (username,albumName,status) values (%s,%s,%s)",(session["username"],albumName,self.status,))
            current_app.config['database'].connection.commit()
        
            #select the latest instance
            cur.execute(f"select albumID from cmalbum where username=%s order by albumID desc limit 1",(session["username"],))
            current_app.config['database'].connection.commit()
            newID=cur.fetchall()
            newID=fetchToDict(cur,newID,outputMany=False)
            cur.close()
            newID=newID['albumID']
        
            #load the album object
            self.albumID=newID
            session["activeAlbumID"]=newID
            self.albumName=albumName
            self.photos={}

            return "/albumCompose"

        except Exception as e:
            return errorHandler(e)
        
    def _updateAlbumName(self,newAlbumName):
        self.albumName=newAlbumName
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"update cmalbum set albumName=%s where albumID=%s",(self.albumName,self.albumID,))
            current_app.config['database'].connection.commit()
            cur.close()
            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))
            return str(e),500

    def _generateDescription(self,photoFile):
        if (self.processor is None) or (self.model is None):
            self._initializeModel()

        inputs = current_app.config["imageProcessor"](photoFile, return_tensors="pt").to(self.device)

        #generate output with model
        out = current_app.config["imageCaptionModel"].generate(**inputs)
        imageDescription=current_app.config["imageProcessor"].decode(out[0], skip_special_tokens=True)

        return imageDescription
    
    def _uploadPhoto(self,photoFile):
        try:
            #uplod to file storage
            # timestamp=datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            # filename=f"{session['username']}-cmphoto-{timestamp}.{photoFile.filename.split('.')[-1]}"
            uniqueName=str(uuid.uuid4())
            filename=f"{session['username']}_{uniqueName}.{photoFile.filename.split('.')[-1]}"
            photoFile.save(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"],filename))

            #generte image description
            photoFileOpened=Image.open(photoFile)
            imageDescription=self._generateDescription(photoFileOpened)

            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from cmphoto where albumID=%s and cover='True'",(session["activeAlbumID"],))
            #set cover or not
            if len(cur.fetchall())<1:
                cover="True"
            else:
                cover="False"
            cur.close()

            #save to database
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"insert into cmphoto (albumID,photoDescription_byModel,photoDirectory,cover) values (%s,%s,%s,%s)",(session["activeAlbumID"],imageDescription,filename,cover))
            cur.execute(f"select photoID,photoDescription_byStudent,photoDescription_byModel,photoDirectory,cover from cmphoto where photoID=LAST_INSERT_ID()")
            newPhoto = cur.fetchall()
            newPhotoContainer=fetchToDict(cur,newPhoto,outputMany=False)
            _updateStatus(cur,self.albumID,self.minPhotos)
            current_app.config['database'].connection.commit()
            cur.close()
            newPhoto=newPhotoContainer

            return jsonify(newPhoto)
        except Exception as e:
            return errorHandler(e)
        
    def _lockCheck(self):
        cur=current_app.config['database'].connection.cursor()
        cur.execute(f"update cmalbum set locked=CASE WHEN(SELECT COUNT(essayID) FROM cmessay where cmessay.albumID=%s and cmessay.essayStatus in ('finalized','mapped'))>0 THEN 1 ELSE 0 END where albumID=%s",(self.albumID,self.albumID,))
        current_app.config['database'].connection.commit()
        cur.close()

    def _unloadModel(self):
        self.processor=None
        self.model=None

    def _teacherBrowse(self,userGroupFilter):
        
        queryParams = []
        filterQuery=""
        
        if userGroupFilter is not None and userGroupFilter!="":
            userGroupFilter=json.loads(userGroupFilter)

            if len(userGroupFilter)==0:
                return jsonify({"studentAlbumStatus":[]})
            
            userGroupFilter=tuple(userGroupFilter)
            filterQuery=f" where userGroup in %s"
            queryParams.append(userGroupFilter)

        query=f"""select lj1.username,workingCount,count(goodAlb.username) as goodCount from (select usr.username, count(workingAlb.albumID) as workingCount FROM (select * from cmuser{filterQuery}) as usr
        LEFT JOIN cmalbum as workingAlb ON usr.username=workingAlb.username GROUP BY usr.username) as lj1
        LEFT JOIN (select * FROM cmalbum where status='good') as goodAlb ON lj1.username=goodAlb.username GROUP BY lj1.username"""
        cur=current_app.config['database'].connection.cursor()
        cur.execute(query,queryParams)
        studentAlbumStatus=cur.fetchall()
        studentAlbumStatus=fetchToDict(cur,studentAlbumStatus,outputMany=True)
        cur.close()

        return jsonify({"studentAlbumStatus":studentAlbumStatus})

    

class cmPhotoClass:
    def __init__(self,photoID,photoDescription_byModel=None,photoDescription_byStudent=None,photoDirectory=None,cover=None):
        self.photoID=photoID
        self.photoDescription_byModel=photoDescription_byModel
        self.photoDescription_byStudent=photoDescription_byStudent
        self.photoDirectory=photoDirectory
        self.cover=cover

        if (photoDescription_byModel is None) and (photoDirectory is None) and (cover is None):
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from cmphoto where photoID=%s",(self.photoID,))
            current_app.config['database'].connection.commit()
            photoData=cur.fetchall()
            photoData=fetchToDict(cur,photoData,outputMany=False)
            cur.close()

            self.photoDescription_byModel=photoData["photoDescription_byModel"]
            self.photoDescription_byStudent=photoData["photoDescription_byStudent"]
            self.photoDirectory=photoData["photoDirectory"]
            self.cover=photoData["cover"]
    
    def _setCover(self):
        self.cover="True"
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"update cmphoto set cover=%s where albumID=(select albumID from cmphoto where photoID=%s)",("False",self.photoID,))
            cur.execute(f"update cmphoto set cover=%s where photoID=%s",(self.cover,self.photoID,))
            current_app.config['database'].connection.commit()
            cur.close()
            return Response(status=204)
        except Exception as e:
            return errorHandler(e)
        

    def _saveEditDescription(self,newPhotoDescription_byStudent):
        self.photoDescription_byStudent=newPhotoDescription_byStudent
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"update cmphoto set photoDescription_byStudent=%s where photoID=%s",(self.photoDescription_byStudent,self.photoID,))
            current_app.config['database'].connection.commit()
            # newID=cur.fetchall()
            # newID=fetchToDict(cur,newID,outputMany=False)
            cur.close()
            return Response(status=204)
        except Exception as e:
            return errorHandler(e)
    
    def _deletePhoto(self,):
        #delete in mysql first
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select albumID from cmphoto where photoID=%s",(self.photoID,))
            albumID=cur.fetchone()[0]
            cur.execute(f"delete from cmphoto where photoID=%s",(self.photoID,))
            _updateStatus(cur,albumID)
            current_app.config['database'].connection.commit()
            cur.close()

            #delete the photo from fileStorage
            os.remove(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"],self.photoDirectory))
            
            #update the photo objects
            # self.photos.pop(photoID,None)
            # self._updateStatus()
            

            return Response(status=204)
        except Exception as e:
            return errorHandler(e)

        #behavior: upload 1, process the caption generation 1 time
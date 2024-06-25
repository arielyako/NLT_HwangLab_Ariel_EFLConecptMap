from cmFunction import configFile
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response, current_app
from MySQLdb._exceptions import OperationalError
from cmFunction.commonFunction import fetchToDict, imageDataHandling
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import os
from werkzeug.utils import secure_filename
import datetime
from PIL import Image
from tqdm import tqdm

rootFolder=configFile.fileStorageConfig["rootFolder"]

class cmAlbumClass:
    def __init__(self,**kwargs):
        self.mysql=current_app.config['database']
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
    
    def _browse(self,albumStatus):
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"SELECT cmalbum.*, IFNULL(cmphoto.photoDirectory, '') AS photoDirectory FROM `cmalbum` LEFT JOIN `cmphoto` ON cmalbum.albumID = cmphoto.albumID AND cmphoto.cover = 'True' WHERE cmalbum.username = %s AND cmalbum.status IN %s ORDER BY cmalbum.dateCreated DESC;",(session["username"],albumStatus,))
            self.mysql.connection.commit()
            albumList=cur.fetchall()
            albumListContainer=fetchToDict(cur,albumList,outputMany=True)
            cur.close()
            albumList=albumListContainer
            imageDataHandling(albumList)

            self.userAlbumCount=len(albumListContainer)
        except OperationalError as e:
            print("error: "+str(e))
        return albumList

    def _load(self):
        try:
            #fetch album property
            cur=self.mysql.connection.cursor()
            cur.execute(f"select * from cmalbum where albumID=%s",(self.albumID,))
            self.mysql.connection.commit()
            album=cur.fetchall()
            album=fetchToDict(cur,album,outputMany=False)
            cur.close()

            #fetch photos from database
            cur=self.mysql.connection.cursor()
            cur.execute(f"select * from cmphoto where albumID=%s",(self.albumID,))
            self.mysql.connection.commit()
            photoList=cur.fetchall()
            photoList=fetchToDict(cur,photoList,outputMany=True)
            cur.close()

            #fill object properties
            self.albumName=album['albumName']
            self.status=album['status']

            #create photo objects from this
            self.photos={}
            for photo in photoList:
                self.photos[photo['photoID']]=cmPhotoClass(photo['photoID'],photo['photoDescription_byModel'],photo['photoDescription_byStudent'],photo['photoDirectory'],photo['cover'])
                if photo['cover']=="True":
                    self.coverPhoto="/cmphotos/"+photo['photoDirectory']
            
        except OperationalError as e:
            print("error: "+str(e))

        self._updateStatus()    
    
    def _new(self):
        self.status="working"
        #insert new album instance
        try:
            albumName=f"my album {self.userAlbumCount+1}"
            cur=self.mysql.connection.cursor()
            cur.execute(f"insert into cmalbum (username,albumName,status) values (%s,%s,%s)",(session["username"],albumName,self.status,))
            self.mysql.connection.commit()
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
        
        #select the latest instance
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select albumID from cmalbum where username=%s order by albumID desc limit 1",(session["username"],))
            self.mysql.connection.commit()
            newID=cur.fetchall()
            newID=fetchToDict(cur,newID,outputMany=False)
            cur.close()
            newID=newID['albumID']
        except OperationalError as e:
            print("error: "+str(e))
        
        #load the album object
        self.albumID=newID
        session["activeAlbumID"]=newID
        self.albumName=albumName
        self.photos={}
    
    def _updateAlbumName(self,newAlbumName):
        self.albumName=newAlbumName
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"update cmalbum set albumName=%s where albumID=%s",(self.albumName,self.albumID,))
            self.mysql.connection.commit()
            cur.close()
            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))
            return jsonify({'errorMessage':str(e)})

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
            timestamp=datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            filename=f"{session['username']}-cmphoto-{timestamp}.{photoFile.filename.split('.')[1]}"
            photoFile.save(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"],filename))

            #generte image description
            photoFileOpened=Image.open(photoFile)
            imageDescription=self._generateDescription(photoFileOpened)

            cur=self.mysql.connection.cursor()
            cur.execute(f"select * from cmphoto where albumID=%s and cover='True'",(session["activeAlbumID"],))
            #set cover or not
            if len(cur.fetchall())<1:
                cover="True"
            else:
                cover="False"
            cur.close()

            #save to database
            cur=self.mysql.connection.cursor()
            cur.execute(f"insert into cmphoto (albumID,photoDescription_byModel,photoDirectory,cover) values (%s,%s,%s,%s)",(session["activeAlbumID"],imageDescription,filename,cover))
            cur.execute(f"select photoID,photoDescription_byStudent,photoDescription_byModel,photoDirectory,cover from cmphoto where photoID=LAST_INSERT_ID()")
            newPhoto = cur.fetchall()
            newPhotoContainer=fetchToDict(cur,newPhoto,outputMany=False)
            self.mysql.connection.commit()
            cur.close()
            newPhoto=newPhotoContainer

            #get the new ID
            # cur=self.mysql.connection.cursor()
            # cur.execute(f"select photoID from cmphoto where albumID=%s order by photoID desc limit 1",(session["activeAlbumID"],))
            # self.mysql.connection.commit()
            # newID=cur.fetchall()
            # newID=fetchToDict(cur,newID,outputMany=False)
            # cur.close()
            # newID=newID['photoID']

            #make new photo object
            # self.photos[newID]=cmPhotoClass(photoID=newID,photoDescription_byModel=imageDescription,photoDescription_byStudent=None,photoDirectory=filename,cover=cover,mysql=self.mysql)

            # status=True
            # return jsonify({'uploadStatus':status})

            #update album status
            
            # return Response(status=204)
            return jsonify(newPhoto)

        except OperationalError as e:
            print("error: "+str(e))
            return jsonify({'errorMessage':str(e)})
        
    def _updateStatus(self):
        if len(self.photos.values())>=self.minPhotos:
            newStatus="good"
        else:
            newStatus="working"
        if self.status!=newStatus:
            self.status=newStatus
            #update mysql
            try:
                cur=self.mysql.connection.cursor()
                cur.execute(f"update cmalbum set status=%s where albumID=%s",(self.status,self.albumID,))
                self.mysql.connection.commit()
                cur.close()
                return Response(status=204)
            except OperationalError as e:
                print("error: "+str(e))

    def _unloadModel(self):
        self.processor=None
        self.model=None
    

class cmPhotoClass:
    def __init__(self,photoID,photoDescription_byModel=None,photoDescription_byStudent=None,photoDirectory=None,cover=None):
        self.mysql=current_app.config['database']
        self.photoID=photoID
        self.photoDescription_byModel=photoDescription_byModel
        self.photoDescription_byStudent=photoDescription_byStudent
        self.photoDirectory=photoDirectory
        self.cover=cover

        if (photoDescription_byModel is None) and (photoDirectory is None) and (cover is None):
            cur=self.mysql.connection.cursor()
            cur.execute(f"select * from cmphoto where photoID=%s",(self.photoID,))
            self.mysql.connection.commit()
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
            cur=self.mysql.connection.cursor()
            cur.execute(f"update cmphoto set cover=%s where albumID=(select albumID from cmphoto where photoID=%s)",("False",self.photoID,))
            cur.execute(f"update cmphoto set cover=%s where photoID=%s",(self.cover,self.photoID,))
            self.mysql.connection.commit()
            cur.close()
            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))
            return jsonify({'errorMessage':str(e)})
        

    def _saveEditDescription(self,newPhotoDescription_byStudent):
        self.photoDescription_byStudent=newPhotoDescription_byStudent
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"update cmphoto set photoDescription_byStudent=%s where photoID=%s",(self.photoDescription_byStudent,self.photoID,))
            self.mysql.connection.commit()
            # newID=cur.fetchall()
            # newID=fetchToDict(cur,newID,outputMany=False)
            cur.close()
            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))
            return jsonify({'errorMessage':str(e)})
    
    def _deletePhoto(self,):
        #delete in mysql first
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"delete from cmphoto where photoID=%s",(self.photoID,))
            self.mysql.connection.commit()
            cur.close()

            #delete the photo from fileStorage
            os.remove(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"],self.photoDirectory))
            
            #update the photo objects
            # self.photos.pop(photoID,None)
            # self._updateStatus()

            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))

        #behavior: upload 1, process the caption generation 1 time
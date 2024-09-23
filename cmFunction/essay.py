from flask import Flask, render_template, request, session, redirect, url_for,jsonify,current_app,Response
from MySQLdb._exceptions import OperationalError
import time
import json, jsons
import datetime
from cmFunction.commonFunction import fetchToDict, imageDataHandling, errorHandler
from cmFunction.album_photo import cmAlbumClass
import re
from cmFunction import configFile

# def fetchToDict(cur,fetch):
#     container=[]
#     for essay in fetch:
#         d = {}
#         for i, col in enumerate(cur.description):
#             if isinstance(essay[i],datetime.datetime):
#                 d[col[0]] = essay[i].strftime("%Y-%m-%d %H:%M:%S")
#             else:
#                 d[col[0]] = essay[i]
#         container.append(d)
#     return container

class cmEssayClass:
    def __init__(self,**kwargs):
        if "essayID" in kwargs:
            self.essayID=kwargs["essayID"]
        elif "activeEssayID_writingActivity1" in session:
            self.essayID=session["activeEssayID_writingActivity1"]
        else:
            self.essayID=None


        self.essayTitle=None
        self.essayContent=None
        self.essayStatus=None
        self.album=None
        self.essayTopic=None
    
    def __call__(self,essayStatus=("working","finalized",)):
        return self._browse(essayStatus)

    def writeEssay(self):
        title=self.essayTitle
        content=self.essayContent
        return title,content

    def _save(self,essayTitle,essayContent):
        try:
            essayTitle=self._cleanText(essayTitle)
            essayContent=self._cleanText(essayContent)
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"insert into cmessay_version (essayID,essayTitle,essayContent) values (%s, %s, %s)",(self.essayID,essayTitle,essayContent))
            # cur.execute(f"update cmessay set essayStatus=CASE 
            #                 WHEN essayStatus = 'finalized' THEN 'working' 
            #                 ELSE essayStatus
            #             END")
            current_app.config["database"].connection.commit()
            cur.close()
            return Response(status=204)
        except Exception as e:
            return errorHandler(e)
        

    def _browse(self,essayStatus,itemOnly=False,allowAddNew=True,restrictions=["mapped"]):
        try:
            cur=current_app.config["database"].connection.cursor()
            # cur.execute(f"select * from cmessay_version where essayID IN (select essayID from cmessay where username=%s)  order by lastModified desc",(session["username"],))
            #cur.execute(f"select * from cmessay a join ( select *, row_number() over (partition by essayID order by lastModified desc) as rn from cmessay_version) b on a.essayID=b.essayID where b.rn=1 and a.username=%s and a.essayStatus in %s order by b.lastModified desc",(session["username"],essayStatus,))
            cur.execute(f"SELECT a.*, b.*, c.photoDirectory FROM cmessay a JOIN ( SELECT *, ROW_NUMBER() OVER (PARTITION BY essayID ORDER BY lastModified DESC) AS rn FROM cmessay_version ) b ON a.essayID = b.essayID LEFT JOIN cmphoto c ON a.albumID = c.albumID AND c.cover = 'True' WHERE b.rn = 1 AND a.username = %s AND a.essayStatus IN %s ORDER BY b.lastModified DESC ",(session["username"],essayStatus,))
            current_app.config["database"].connection.commit()
            essayList=cur.fetchall()
            essayListContainer=fetchToDict(cur,essayList,outputMany=True)
            cur.close()
            essayList=essayListContainer
            for essay in essayList:
                if essay["essayContent"] is not None:
                    essay["essayContent"]=essay["essayContent"][:250]
            imageDataHandling(essayList)
            # return essayList
            if itemOnly:
                return jsonify(essayList)
            else:
                return jsonify({"items":essayList,"allowAddNew":allowAddNew,"restrictions":restrictions})
        except Exception as e:
            return errorHandler(e)
            
        

    def _load(self,loadForEdit=False): #progress
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"SELECT essayVer.essayTitle, essayDetail.essayStatus, essayVer.essayContent, essayDetail.albumID, essayDetail.essayTopic FROM ( SELECT * FROM cmessay_version WHERE essayID = %s ORDER BY lastModified DESC LIMIT 1 ) AS essayVer LEFT JOIN ( SELECT cmessay.albumID,cmessay.essayID,cmessay.essayStatus, cmessay.essayTopic FROM cmessay ) AS essayDetail ON essayVer.essayID = essayDetail.essayID;",(self.essayID,))
            current_app.config["database"].connection.commit()
            essayList=cur.fetchall()
            essayDetail=fetchToDict(cur,essayList,outputMany=False)
            cur.close()

            self.essayTitle=essayDetail['essayTitle']
            self.essayContent=essayDetail['essayContent']
            # self.essayStatus=essayDetail["essayStatus"]
            self.essayTopic=essayDetail['essayTopic']
            
            if essayDetail['albumID']:
                self.album=cmAlbumClass(albumID=essayDetail['albumID'])
                self.album._load()

            if loadForEdit:
                if essayDetail["essayStatus"]=="finalized":
                    self._changeStatus("working")
                    self.album._lockCheck()
                return jsonify(jsons.dump(self))
            
        except Exception as e:
            return errorHandler(e)
        
        
        # print("essay loaded: ",self.essayID)
    
    def _new(self):
        #insert new essay instance
        try:
            currentEssayTopic=configFile.experimentalConfig["currentTopic"]
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"insert into cmessay (username,essayTopic) values (%s,%s)",(session["username"],currentEssayTopic,))
            cur.execute("SELECT LAST_INSERT_ID()")
            self.essayID = cur.fetchone()[0]
            current_app.config["database"].connection.commit()


            cur.execute(f"select essayID from cmessay where username=%s order by essayID desc limit 1",(session["username"],))
            current_app.config["database"].connection.commit()
            newID=cur.fetchall()
            newID=fetchToDict(cur,newID,outputMany=False)

            newID=newID['essayID']

            
            #insert the first blank version of essay version

            cur.execute(f"insert into cmessay_version (essayID) values (%s)",(newID,))
            current_app.config["database"].connection.commit()
            cur.close()

            
        
            #load the essay object
            self.essayID=newID
            session["activeEssayID_writingActivity1"]=newID
            self.essayContent=None
            self.essayTitle=None
            self.album=None

            return "/writingActivity1"
        except Exception as e:
            return errorHandler(e)
    
    def _finalize(self,essayTitle,essayContent):
        try:
            self._save(essayTitle,essayContent)
            #check the album status first
            self._load()
            if self.essayTitle:
                cleanedTitle=self.essayTitle.strip()
            numWords=len(self.essayContent.strip())
            if self.album is not None and self.album.status=="good" and cleanedTitle is not None and cleanedTitle!="" and numWords is not None and numWords>=90:
                self._changeStatus("finalized")
                self.album._lockCheck()            
                return Response(status=204)
            else:
                return "there are some bad changes to this essay. This could be you removed some photos before or you did illegal stuff by modifying html elements. You can use other album or upload at least 3 photos in this album.",500
        except Exception as e:
            return errorHandler(e)
        
    def _changeStatus(self,status):

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"update cmessay set essayStatus=%s where essayID=%s",(status,self.essayID))
        current_app.config["database"].connection.commit()
        cur.close()

    
    def _unfinalize(self):

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"update cmessay set essayStatus=%s where essayID=%s",("working",self.essayID))
        current_app.config["database"].connection.commit()
        cur.close()

    
    def _cleanText(self,text):
        htmlTags=re.compile("<.*?>|&[a-z]+;")
        cleanedtext=re.sub(htmlTags,'',text)
        return cleanedtext
    
    def _selectAlbum(self,albumID):
        try:
            #update database first
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update cmessay set albumID=%s where essayID=%s",(albumID,self.essayID))
            current_app.config["database"].connection.commit()
            cur.close()

            if self.album is None:
                self.album=cmAlbumClass(albumID=albumID)

            #add or change the album object
            self.album._load()
            coverPhotoDirectory=self.album.coverPhoto

            #return new cover photo from album if success
            return jsonify({'newCoverPhoto':coverPhotoDirectory,"allPhotos":jsons.dump(self.album)})
        except Exception as e:
            return errorHandler(e)
    
    def _getTopic(self):
        try:
            topics=configFile.experimentalConfig["topics"]
            currentTopic=configFile.experimentalConfig["currentTopic"]
            return jsonify({"topics":{topicID:{"topicName":topic["topicName"]} for topicID, topic in topics.items()},"currentTopic":currentTopic})
        except Exception as e:
            return errorHandler(e)
    
    def _selectTopic(self,selectedTopic):
        try:
            #update database
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update cmessay set essayTopic=%s where essayID=%s",(selectedTopic,self.essayID))
            current_app.config["database"].connection.commit()
            cur.close()

            return Response(status=204)
        except Exception as e:
            return errorHandler(e)



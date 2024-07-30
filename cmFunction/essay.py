from flask import Flask, render_template, request, session, redirect, url_for,jsonify,current_app,Response
from MySQLdb._exceptions import OperationalError
import time
import json, jsons
import datetime
from cmFunction.commonFunction import fetchToDict, imageDataHandling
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
        essayTitle=self._cleanText(essayTitle)
        essayContent=self._cleanText(essayContent)
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"insert into cmessay_version (essayID,essayTitle,essayContent) values (%s, %s, %s)",(self.essayID,essayTitle,essayContent))
            current_app.config["database"].connection.commit()
            cur.close()
            time.sleep(1)
            return Response(status=204)
        except OperationalError as e:
            print("error: "+str(e))
            time.sleep(1)
            return e,500
        

    def _browse(self,essayStatus):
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
            print(essayList)
            imageDataHandling(essayList)
        except OperationalError as e:
            print("error: "+str(e))
            
        return essayList

    def _load(self): #progress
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

            if essayDetail["essayStatus"]=="finalized":
                self._changeStatus("working")
            
            if essayDetail['albumID']:
                self.album=cmAlbumClass(albumID=essayDetail['albumID'])
                self.album._load()

            return jsonify(jsons.dump(self))
            
        except OperationalError as e:
            print("error: "+str(e))
            return str(e),500
        
        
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
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
            return str(e),500

        #select the latest instance
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select essayID from cmessay where username=%s order by essayID desc limit 1",(session["username"],))
            current_app.config["database"].connection.commit()
            newID=cur.fetchall()
            newID=fetchToDict(cur,newID,outputMany=False)
            cur.close()
            newID=newID['essayID']
        except OperationalError as e:
            print("error: "+str(e))
            
        #insert the first blank version of essay version
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"insert into cmessay_version (essayID) values (%s)",(newID,))
            current_app.config["database"].connection.commit()
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
        
        #load the essay object
        self.essayID=newID
        session["activeEssayID_writingActivity1"]=newID
        self.essayContent=None
        self.essayTitle=None
        self.album=None
    
    def _finalize(self,essayTitle,essayContent):
        self._save(essayTitle,essayContent)
        self._changeStatus("finalized")
    
    def _changeStatus(self,status):
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update cmessay set essayStatus=%s where essayID=%s",(status,self.essayID))
            current_app.config["database"].connection.commit()
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
            return e
    
    def _unfinalize(self):
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update cmessay set essayStatus=%s where essayID=%s",("working",self.essayID))
            current_app.config["database"].connection.commit()
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
    
    def _unload(self):
        self.essayID=None
        self.essayTitle=None
        self.essayContent=None
        self.essayStatus=None
    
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
            return jsonify({'newCoverPhoto':coverPhotoDirectory})
        except OperationalError as e:
            print("error: "+str(e))
            return str(e),500
    
    def _getTopic(self):
        try:
            topics=configFile.experimentalConfig["topics"]
            currentTopic=configFile.experimentalConfig["currentTopic"]
            return jsonify({"topics":{topicID:{"topicName":topic["topicName"]} for topicID, topic in topics.items()},"currentTopic":currentTopic})
        except Exception as e:
            return str(e),500
    
    def _selectTopic(self,selectedTopic):
        try:
            #update database
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update cmessay set essayTopic=%s where essayID=%s",(selectedTopic,self.essayID))
            current_app.config["database"].connection.commit()
            cur.close()

            return Response(status=204)
        except Exception as e:
            print("error: "+str(e))
            return str(e),500



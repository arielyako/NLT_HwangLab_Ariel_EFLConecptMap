from flask import Flask, render_template, request, session, redirect, url_for,jsonify,current_app,make_response,Response
from MySQLdb._exceptions import OperationalError
import time
import json, jsons
import datetime
from cmFunction.commonFunction import fetchToDict, imageDataHandling
from cmFunction.essay import cmEssayClass
from cmFunction import configFile
import re
import traceback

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

class cmEssayRevisionClass:
    def __init__(self,**kwargs):
        self.mysql=current_app.config["database"]

        if "essayRevisionID" in kwargs:
            self.essayRevisionID=kwargs["essayRevisionID"]
        elif "activeEssayRevision" in session:
            self.essayRevisionID=session["activeEssayRevision"]
        else:
            self.essayRevisionID=None


        self.draftEssay=None
        self.essayStatus=None
        self.viewCount=0
        self.username=None

    def _browse(self):
        try:
            cur=current_app.config["database"].connection.cursor()
            # cur.execute(f"select * from cmessay_version where essayID IN (select essayID from cmessay where username=%s)  order by lastModified desc",(session["username"],))
            #cur.execute(f"select * from cmessay a join ( select *, row_number() over (partition by essayID order by lastModified desc) as rn from cmessay_version) b on a.essayID=b.essayID where b.rn=1 and a.username=%s and a.essayStatus in %s order by b.lastModified desc",(session["username"],essayStatus,))
            cur.execute(f"""SELECT cmessayrevision.essayRevisionID as essayID, cmessay_version.essayTitle, cmessay.albumID, cmphoto.photoDirectory, cmessayrevision.essayRevisionContent as essayContent,cmessayrevision.essayStatus, cmessayrevision.lastModified FROM (select * from cmessayrevision where username=%s) as cmessayrevision LEFT JOIN cmessay ON cmessay.essayID = cmessayrevision.draftEssayID LEFT JOIN ( SELECT essayID, essayTitle FROM ( SELECT essayID, essayTitle, lastModified, ROW_NUMBER() OVER(PARTITION BY essayID ORDER BY lastModified DESC) as rn FROM cmessay_version ) tmp WHERE rn = 1 ) cmessay_version ON cmessay.essayID = cmessay_version.essayID LEFT JOIN cmphoto ON cmessay.albumID = cmphoto.albumID AND cmphoto.cover = 'True'""",(session["username"],))
            essayList=cur.fetchall()
            essayListContainer=fetchToDict(cur,essayList,outputMany=True)
            cur.close()
            essayList=essayListContainer
            for essay in essayList:
                if essay["essayContent"] is not None:
                    essay["essayContent"]=json.loads(essay["essayContent"])
                    paragraphText=[paragraphJson["paragraph"] for paragraphJson in essay["essayContent"]]
                    paragraphText="\n".join(paragraphText)
                    paragraphText=paragraphText[:250]
                    essay["essayContent"]=paragraphText
            imageDataHandling(essayList)

            return jsonify({"items":essayList,"allowAddNew":True,"restrictions":None})
        except OperationalError as e:
            print("error: "+str(e))
            return str(e),500
    
    def _peerBrowse(self,topRecommendation=False):
        try:
            cur=current_app.config["database"].connection.cursor()
            # cur.execute(f"select * from cmessay_version where essayID IN (select essayID from cmessay where username=%s)  order by lastModified desc",(session["username"],))
            #cur.execute(f"select * from cmessay a join ( select *, row_number() over (partition by essayID order by lastModified desc) as rn from cmessay_version) b on a.essayID=b.essayID where b.rn=1 and a.username=%s and a.essayStatus in %s order by b.lastModified desc",(session["username"],essayStatus,))
            query=f"""SELECT cmessayrevision.essayRevisionID as essayID, cmessay_version.essayTitle, cmessay.albumID, cmphoto.photoDirectory, cmessayrevision.essayRevisionContent as essayContent,cmessayrevision.essayStatus, cmessayrevision.lastModified, cmuser.realName as author, cmessayrevision.viewCount FROM (select * from cmessayrevision) as cmessayrevision LEFT JOIN cmessay ON cmessay.essayID = cmessayrevision.draftEssayID LEFT JOIN ( SELECT essayID, essayTitle FROM ( SELECT essayID, essayTitle, lastModified, ROW_NUMBER() OVER(PARTITION BY essayID ORDER BY lastModified DESC) as rn FROM cmessay_version ) tmp WHERE rn = 1 ) cmessay_version ON cmessay.essayID = cmessay_version.essayID LEFT JOIN cmphoto ON cmessay.albumID = cmphoto.albumID AND cmphoto.cover = 'True' LEFT JOIN cmuser ON cmessayrevision.username=cmuser.username order by cmessayrevision.viewCount DESC"""
            if topRecommendation:
                limit=configFile.experimentalConfig["topRecommendationLimit"]+1
                query=query+" limit %s"
                cur.execute(query,(limit,))
            else:
                limit=None
                cur.execute(query)
            essayList=cur.fetchall()
            essayListContainer=fetchToDict(cur,essayList,outputMany=True)
            cur.close()
            essayList=essayListContainer
            for essay in essayList:
                if essay["essayContent"] is not None:
                    essay["essayContent"]=json.loads(essay["essayContent"])
                    paragraphText=[paragraphJson["paragraph"] for paragraphJson in essay["essayContent"]]
                    paragraphText="\n".join(paragraphText)
                    paragraphText=paragraphText[:250]
                    essay["essayContent"]=paragraphText
            imageDataHandling(essayList)

            return jsonify({"items":essayList,"allowAddNew":False,"restrictions":None,"cardType":"link","filters":["essayTitle","author"],"limit":limit})
        except OperationalError as e:
            print("error: "+str(e))
            return str(e),500

    def _new(self):
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"insert into cmessayrevision (username) values (%s)",(session["username"],))
            cur.execute("SELECT LAST_INSERT_ID()")
            self.essayRevisionID = cur.fetchone()[0]
            current_app.config["database"].connection.commit()
            cur.close()
            return self.essayRevisionID
        except Exception as e:
            return str(e),500

    def _load(self,allowWrite=True):

        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select * from cmessayrevision where essayRevisionID=%s",(self.essayRevisionID,))
            essayRevision=cur.fetchall()
            essayRevision=fetchToDict(cur,essayRevision,outputMany=False)
            cur.close()

            if essayRevision["essayRevisionContent"] is not None:
                essayRevision["essayRevisionContent"]=json.loads(essayRevision["essayRevisionContent"])

            if "smartNote" in essayRevision and essayRevision['smartNote'] is not None:
                essayRevision["smartNote"]=json.loads(essayRevision["smartNote"])
                self.smartNotes=essayRevision["smartNote"]

            draftEssayID=essayRevision["draftEssayID"]

            if draftEssayID is None:
                pass
            else:
                self.draftEssay=cmEssayClass(essayID=draftEssayID)
                self.draftEssay._load()
                # self.essayTitle=self.draftEssay.essayTitle
            
            
            self.essayRevisionContent=essayRevision["essayRevisionContent"]
            
            self.viewCount=int(essayRevision["viewCount"])
            self.username=essayRevision["username"]

            if essayRevision["essayStatus"]=="revision_finalized":
                self._unfinalize()

            response=jsons.dump(self)
            response["allowWrite"]=allowWrite

            return jsonify(response)
        except Exception as e:
            traceback.print_exc()
            return str(e),500
    
    def _selectDraft(self,draftEssayID):
        try: 
            self.draftEssay=cmEssayClass(essayID=draftEssayID)
            self.draftEssay._load()
            self.essayRevisionContent=self.constructEssayScaffodling()

            if hasattr(self,"constructSmartNotes"):
                self.smartNotes=self.constructSmartNotes()

            return jsonify(jsons.dump(self))
        except Exception as e:
            traceback.print_exc()
            return str(e),500


    def _save(self,draftEssayID,currentEssayRevisionContent=None,currentNoteContent=None):
        try:
            # currentEssayRevisionContent=json.loads(currentEssayRevisionContent)
            # currentNoteContent=json.loads(currentNoteContent)

            draftEssayID=int(draftEssayID)
            cur=current_app.config["database"].connection.cursor()

            if currentNoteContent is not None:
                cur.execute(f"insert into cmessayrevision_version (essayRevisionID,draftEssayID,essayRevisionContent,smartNote) values (%s,%s,%s,%s)",(self.essayRevisionID,draftEssayID,currentEssayRevisionContent,currentNoteContent))
                cur.execute(f"update cmessayrevision set draftEssayID=%s,essayRevisionContent=%s,smartNote=%s,lastModified=CURRENT_TIMESTAMP() where essayRevisionID=%s",(draftEssayID,currentEssayRevisionContent,currentNoteContent,self.essayRevisionID,))
            else:
                cur.execute(f"insert into cmessayrevision_version (essayRevisionID,draftEssayID,essayRevisionContent,smartNote) values (%s,%s,%s,%s)",(self.essayRevisionID,draftEssayID,currentEssayRevisionContent,currentNoteContent))
                cur.execute(f"update cmessayrevision set draftEssayID=%s,essayRevisionContent=%s,smartNote=%s,lastModified=CURRENT_TIMESTAMP() where essayRevisionID=%s",(draftEssayID,currentEssayRevisionContent,currentNoteContent,self.essayRevisionID,))

            current_app.config["database"].connection.commit()


            cur.close()

            return Response(status=204)
        except Exception as e:
            return str(e),500
    
    def _finalize(self):
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update cmessayrevision set essayStatus=%s where essayRevisionID=%s",("revision_finalized",self.essayRevisionID,))
            current_app.config["database"].connection.commit()
            cur.close()
            return Response(status=204)
        except Exception as e:
            return str(e),500
        
    def _unfinalize(self):
        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"update cmessayrevision set essayStatus=%s where essayRevisionID=%s",("revision_working",self.essayRevisionID,))
        current_app.config["database"].connection.commit()
        cur.close()
    
    def constructSmartNotes(self):
        draftEssayID=self.draftEssay.essayID

        cur=current_app.config["database"].connection.cursor()
        # cur.execute(f"SELECT noteSectionID,noteSectionName FROM `smartnotesection` WHERE noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        # # self.mysql.connection.commit()
        # noteSections=cur.fetchall()
        # noteSections=fetchToDict(cur,noteSections,outputMany=True)

        cur.execute(f"SELECT smartnotesection.noteSectionID,smartnotesection.noteSectionName,ainote.questionID,ainote.question,ainote.answer,ainote.response FROM ainote INNER JOIN smartnotesection ON ainote.noteSectionID = smartnotesection.noteSectionID where smartnotesection.noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        AINotes=cur.fetchall()
        AINotes=fetchToDict(cur,AINotes,outputMany=True)

        cur.execute(f"SELECT freenote.noteSectionID,freenote.freeNoteContent from freenote where noteSectionID in (select noteSectionID from smartnotesection where noteID=(select noteID from smartnote where essayID=%s))",(draftEssayID,))

        freeNotes=cur.fetchall()
        freeNotes=fetchToDict(cur,freeNotes,outputMany=True)

        cur.close()

        smartNotes={}
        for rawAINote in AINotes:
            if rawAINote["noteSectionID"] not in smartNotes:
                smartNotes[rawAINote["noteSectionID"]]={}
                smartNotes[rawAINote["noteSectionID"]]["subtitle"]=rawAINote["noteSectionName"]
                smartNotes[rawAINote["noteSectionID"]]["noteSectionContent"]={"AINotes":[],"freeNotes":[]}
                # smartNotes[rawAINote["noteSectionID"]]["AINotes"]=[]
                # smartNotes[rawAINote["noteSectionID"]]["freeNotes"]=[]
            AINote={"id":rawAINote["questionID"],"content":{"question":rawAINote["question"],"answer":rawAINote["answer"],"response":rawAINote["response"]},"checked":False}
            smartNotes[rawAINote["noteSectionID"]]["noteSectionContent"]["AINotes"].append(AINote)
            # smartNotes[rawAINote["noteSectionID"]]["noteSectionContent"]["freeNotes"].append(testFreeNotes)

        for rawFreeNote in freeNotes:
            if rawFreeNote["freeNoteContent"] is not None:
                rawFreeNote["freeNoteContent"]=json.loads(rawFreeNote["freeNoteContent"])
                for idx,itemText in enumerate(rawFreeNote["freeNoteContent"]):
                    item={"id":idx,"content":itemText,"checked":False}
                    smartNotes[rawFreeNote["noteSectionID"]]["noteSectionContent"]["freeNotes"].append(item)

        smartNotes_correctedFormat=[]
        for id in smartNotes:
            smartNotes[id]["sectionID"]=id
            smartNotes_correctedFormat.append(smartNotes[id])

        
        # for noteSection in noteSections:
        #     noteSectionDict={}
        #     noteSectionDict["sectionID"]=noteSections["noteSectionID"]
        #     noteSectionDict["subtitle"]=noteSections["noteSectionName"]
        #     noteSectionDict["noteSectionContent"]={}
        #     noteSectionDict["noteSectionContent"]["AINotes"]=[]
        #     noteSectionDict["noteSectionContent"]["freeNotes"]=[]

            
        #     smartNotes.append(noteSectionDict)

        smartNotes=smartNotes_correctedFormat

        return smartNotes
    
    def constructEssayScaffodling(self):
        draftEssayID=self.draftEssay.essayID

        #query the database

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"SELECT noteSectionID,noteSectionName FROM `smartnotesection` WHERE noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        scaffoldings=cur.fetchall()
        scaffoldings=fetchToDict(cur,scaffoldings,outputMany=True)
        cur.close()

        essayRevisionContent=[]
        for scaffolding in scaffoldings:
            scaffoldingContent={}
            scaffoldingContent["sectionID"]=scaffolding["noteSectionID"]
            scaffoldingContent["subtitle"]=scaffolding["noteSectionName"]
            scaffoldingContent["paragraph"]=None
            essayRevisionContent.append(scaffoldingContent)

        # essayRevisionContent=sampleEssayRevisionContent
        return essayRevisionContent
    
    def _increaseViewCount(self):
        self._load()
        if session["username"]!=self.username:
            try:
                cur=current_app.config["database"].connection.cursor()
                cur.execute(f"insert into cmessayrevision_view (username,essayRevisionID) values (%s,%s)",(session["username"],self.essayRevisionID,))
                cur.execute(f"update cmessayrevision set viewCount=viewCount+1 where essayRevisionID=%s",{self.essayRevisionID})
                current_app.config["database"].connection.commit()
                cur.close()
                return jsonify({"viewCountCode":1})
            except Exception as e:
                return str(e),500
        else:
            return jsonify({"viewCountCode":0})
        
class cmEssayRevisionClass_EG(cmEssayRevisionClass):
    def __init___(self):
        super().__init__()
        self.tableName="cmessayrevision"

    def constructSmartNotes(self):
        draftEssayID=self.draftEssay.essayID

        cur=current_app.config["database"].connection.cursor()
        # cur.execute(f"SELECT noteSectionID,noteSectionName FROM `smartnotesection` WHERE noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        # # self.mysql.connection.commit()
        # noteSections=cur.fetchall()
        # noteSections=fetchToDict(cur,noteSections,outputMany=True)

        cur.execute(f"SELECT smartnotesection.noteSectionID,smartnotesection.noteSectionName,ainote.questionID,ainote.question,ainote.answer,ainote.response FROM ainote INNER JOIN smartnotesection ON ainote.noteSectionID = smartnotesection.noteSectionID where smartnotesection.noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        AINotes=cur.fetchall()
        AINotes=fetchToDict(cur,AINotes,outputMany=True)

        cur.execute(f"SELECT freenote.noteSectionID,freenote.freeNoteContent from freenote where noteSectionID in (select noteSectionID from smartnotesection where noteID=(select noteID from smartnote where essayID=%s))",(draftEssayID,))

        freeNotes=cur.fetchall()
        freeNotes=fetchToDict(cur,freeNotes,outputMany=True)

        cur.close()

        smartNotes={}
        for rawAINote in AINotes:
            if rawAINote["noteSectionID"] not in smartNotes:
                smartNotes[rawAINote["noteSectionID"]]={}
                smartNotes[rawAINote["noteSectionID"]]["subtitle"]=rawAINote["noteSectionName"]
                smartNotes[rawAINote["noteSectionID"]]["noteSectionContent"]={"AINotes":[],"freeNotes":[]}
                # smartNotes[rawAINote["noteSectionID"]]["AINotes"]=[]
                # smartNotes[rawAINote["noteSectionID"]]["freeNotes"]=[]
            AINote={"id":rawAINote["questionID"],"content":{"question":rawAINote["question"],"answer":rawAINote["answer"],"response":rawAINote["response"]},"checked":False}
            smartNotes[rawAINote["noteSectionID"]]["noteSectionContent"]["AINotes"].append(AINote)
            # smartNotes[rawAINote["noteSectionID"]]["noteSectionContent"]["freeNotes"].append(testFreeNotes)

        for rawFreeNote in freeNotes:
            if rawFreeNote["freeNoteContent"] is not None:
                rawFreeNote["freeNoteContent"]=json.loads(rawFreeNote["freeNoteContent"])
                for idx,itemText in enumerate(rawFreeNote["freeNoteContent"]):
                    item={"id":idx,"content":itemText,"checked":False}
                    smartNotes[rawFreeNote["noteSectionID"]]["noteSectionContent"]["freeNotes"].append(item)

        smartNotes_correctedFormat=[]
        for id in smartNotes:
            smartNotes[id]["sectionID"]=id
            smartNotes_correctedFormat.append(smartNotes[id])

        
        # for noteSection in noteSections:
        #     noteSectionDict={}
        #     noteSectionDict["sectionID"]=noteSections["noteSectionID"]
        #     noteSectionDict["subtitle"]=noteSections["noteSectionName"]
        #     noteSectionDict["noteSectionContent"]={}
        #     noteSectionDict["noteSectionContent"]["AINotes"]=[]
        #     noteSectionDict["noteSectionContent"]["freeNotes"]=[]

            
        #     smartNotes.append(noteSectionDict)

        smartNotes=smartNotes_correctedFormat

        return smartNotes
    
    def constructEssayScaffodling(self):
        draftEssayID=self.draftEssay.essayID

        #query the database

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"SELECT noteSectionID,noteSectionName FROM `smartnotesection` WHERE noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        scaffoldings=cur.fetchall()
        scaffoldings=fetchToDict(cur,scaffoldings,outputMany=True)
        cur.close()

        essayRevisionContent=[]
        for scaffolding in scaffoldings:
            scaffoldingContent={}
            scaffoldingContent["sectionID"]=scaffolding["noteSectionID"]
            scaffoldingContent["subtitle"]=scaffolding["noteSectionName"]
            scaffoldingContent["paragraph"]=None
            essayRevisionContent.append(scaffoldingContent)

        # essayRevisionContent=sampleEssayRevisionContent
        return essayRevisionContent
    
class cmEssayRevisionClass_CG(cmEssayRevisionClass):
    def __init___(self):
        super().__init__()
        self.tableName="cmessayrevision_cg1"
    
    def constructEssayScaffolding(self):
        essayTopic=self.draftEssay.essayTopic
        scaffoldingForCG=configFile.experimentalConfig["topics"][essayTopic]["scaffoldingForCG"]

        essayRevisionContent=[{"sectionID":idx,"subtitle":subtitle.title(),"paragraph":None} for idx,subtitle in enumerate(scaffoldingForCG)]

        return essayRevisionContent
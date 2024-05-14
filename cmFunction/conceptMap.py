from cmFunction import configFile
from flask import Response,current_app
import warnings
warnings.filterwarnings('ignore')
import json

from flask import session
from cmFunction.commonFunction import fetchToDict 
from MySQLdb._exceptions import OperationalError

from cmFunction.expertEssay import cmExpertEssayClass

class expertConceptMapClass:
    def __init__(self,node=None):
        self.mapID=None
        self.mysql=current_app.config["database"]
        self.essayID=session["activeEssay_AIInteraction"]
        self.node=None
        
        # try:
        #     cur=self.mysql.connection.cursor()
        #     cur.execute(f"select expertEssayID from cmexpertessay where essayID=%s",(self.essayID,))
        #     self.mysql.connection.commit()
        #     expertEssayID=cur.fetchall()
        #     expertEssayIDContainer=fetchToDict(cur,expertEssayID,outputMany=False)
        #     cur.close()
        #     expertEssayID=expertEssayIDContainer["expertEssayID"]
        # except OperationalError as e:
        #     print("error: "+str(e))
        #     print(e)
        
        self.expertEssayID=1
        #TODO:
        #query the database to get the expertEssayID from essayID
        self.expertEssay=cmExpertEssayClass()
        self.expertEssay._new_load()
        #after fixing the essay object, call essay object here instead
    
    def generateMap(self):
        pass

    def _new_load(self):
        
        #query the database
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select mapID,mapData from cmexpert where expertEssayID=%s",(self.expertEssay.expertEssayID,))
            self.mysql.connection.commit()
            expertConceptMap=cur.fetchall()
            expertConceptMapContainer=fetchToDict(cur,expertConceptMap,outputMany=False)
            cur.close()
            expertConceptMap=expertConceptMapContainer
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
        
        self.mapID=expertConceptMap["mapID"]
        

        try:
            self.mapData=json.loads(expertConceptMap["mapData"])
        except json.JSONDecodeError:
            print("Invalid JSON string")

        
class nodeClass:
    def __init__(self,nodeID,mysql=None):
        self.mysql=mysql
        self.nodeID=nodeID

    def _loadInfo(self):
        #query the database
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select nodeName,nodeInfo from cmexpertinfo where mapID=(select mapID from cmexpert where expertEssayID=(select expertEssayID from cmexpertessay where essayID=%s)) and nodeID=%s",(session["activeEssay_AIInteraction"],self.nodeID,))
            self.mysql.connection.commit()
            nodeInfo=cur.fetchall()
            nodeInfoContainer=fetchToDict(cur,nodeInfo,outputMany=False)
            cur.close()
            nodeInfo=nodeInfoContainer
        except OperationalError as e:
            print("error: "+str(e))
            print(e)

        if nodeInfo:
            return nodeInfo["nodeName"],nodeInfo["nodeInfo"]
        else:
            print("generate first")
            
        
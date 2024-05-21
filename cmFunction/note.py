from cmFunction import configFile
from flask import Response, current_app,session
import warnings
warnings.filterwarnings('ignore')
from langchain.prompts import ChatPromptTemplate,PromptTemplate
from langchain.chains import LLMChain, SequentialChain
import datetime
from cmFunction.essay import cmEssayClass
from cmFunction.expertEssay import cmExpertEssayClass
from cmFunction.commonFunction import fetchToDict 
from MySQLdb._exceptions import OperationalError


class noteClass:
    def __init__(self):
        self.mysql=current_app.config["database"]
        self.expertEssay=cmExpertEssayClass()
        self.expertEssay._new_load()
        self.noteID=None
    
    def registerSection(self):
        values = [(self.noteID, subtitle) for subtitle in self.expertEssay.subtitles]
        try:
            cur=self.mysql.connetion.cursor()
            cur.executemany(f"insert into smartnotesection (noteID,noteSectionName) values (%s,%s)",(values))
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
    
    def generateQuestions(self):
        pass


            


    def _new_load(self):
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select noteID from smartnote where essayID=%s",(session["activeEssay_AIInteraction"],))
            self.mysql.connection.commit()
            expertConceptMap=cur.fetchall()
            expertConceptMapContainer=fetchToDict(cur,expertConceptMap,outputMany=False)
            cur.close()
            expertConceptMap=expertConceptMapContainer
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
        self.noteContent={"introduction":None, "The Kerupuk and Chili Sauce":None, "The Satay Seller and His Store":None, "The Chicken Satay and Lontong":None, "conclusion":None}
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

        temp=[{'subtitle': 'introduction',
        'question': [{"question":'Can you provide more specific reasons why you think chicken satay is delicious?',"answer":""},
        {"question":'How does chicken satay relate to Indonesian culture beyond just being a traditional food?',"answer":""},
        {"question":'Is there a personal anecdote or memory that makes chicken satay special to you?',"answer":""}],"freeNote":None},
        {'subtitle': 'The Kerupuk and Chili Sauce',
        'question': [{"question":'Can you describe the texture or flavor of lontong and how it complements the satay?',"answer":""},
        {"question":'How does the crunchy texture of the crackers enhance the eating experience?',"answer":""},
        {"question":'Are there other common pairings or complements to chicken satay in Indonesian cuisine?',"answer":""}],"freeNote":None},
        {'subtitle': 'The Satay Seller and His Store',
        'question': [{"question":"What specific features of the satay seller's personality make them friendly?","answer":""},
        {"question":'Can you describe the atmosphere or ambiance of the place near your dormitory?',"answer":""},
        {"question":'How does the cheap price of the satay affect your experience or enjoyment of it?',"answer":""}],"freeNote":None},
        {'subtitle': 'The Chicken Satay and Lontong',
        'question': [{"question":'Can you explain why the bamboo skewer is used instead of other materials?',"answer":""},
        {"question":'How does the charcoal grill affect the flavor or texture of the chicken?',"answer":""},
        {"question":'Are there any variations or regional differences in the way chicken satay is prepared?',"answer":""}],"freeNote":None},
        {'subtitle': 'conclusion',
        'question': [{"question":'Can you summarize the main points or features of chicken satay that make it special?',"answer":""},
        {"question":'How does chicken satay reflect or represent Indonesian culture or identity?',"answer":""},
        {"question":"Is there a final thought or recommendation you'd like to leave the reader with?","answer":""}],"freeNote":None}]
        # self.noteContent={"introduction":None, "The Kerupuk and Chili Sauce":None, "The Satay Seller and His Store":None, "The Chicken Satay and Lontong":None, "conclusion":None}
        self.noteContent=temp
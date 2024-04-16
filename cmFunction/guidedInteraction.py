from cmFunction import configFile
from flask import Response
import warnings
warnings.filterwarnings('ignore')
from langchain.prompts import ChatPromptTemplate,PromptTemplate
from langchain.chains import LLMChain, SequentialChain
import datetime
from cmFunction.essay import cmEssayClass
from cmFunction.commonFunction import fetchToDict 
from MySQLdb._exceptions import OperationalError

from langchain_openai import ChatOpenAI

class cmGuidedInteractionHandlerClass:
    def __init__(self,mysql):
        self.mysql=mysql
        self.guidedInteractions={}


    
    def _generateFirstInteraction(self):
        #test data
        guidedguidedInteractionList = [
                                {"question":'Introduction: The essay currently discusses sushi in general. It could be improved by specifically introducing your favorite food at Kura Sushi.',"answer":None},
                                {"question":'The Noodle Bowl: The essay does not currently describe a bowl of noodles with meat and vegetables.',"answer":None},
                                {"question":'The Green Tea: The essay does not currently discuss a bowl of green tea.',"answer":None},
                                {"question":'The Red Soup: The essay does not currently describe a red bowl of soup with meat and vegetables.',"answer":None},
                                {"question":'Conclusion: The essay concludes by discussing the sensory experience of eating sushi.',"answer":None}
                            ]
        return guidedguidedInteractionList
    
    def _new(self,essayID):
        #generate with GPT

        #test data
        newGuidedInteractionQuestion="you should explain the reason why you like the noodle"
        
        #save it to the database
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"insert into cmguidedinteraction (essayID,question) values (%s,%s)",(essayID,newGuidedInteractionQuestion),)
            cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
            newID = cur.fetchone()[0]
            self.mysql.connection.commit()
            cur.close()

        except OperationalError as e:
            print("error: "+str(e))
            print(e)

        #make the object and append it
        # self.guidedInteractions[newID]=cmGuidedInteractionClass(newID,newGuidedInteractionQuestion)

        #should return ID and content
        return newID,newGuidedInteractionQuestion

    def _new_load(self,essayID):
        #query the database
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select guidedInteractionID,question,answer from cmguidedinteraction where essayID=%s",(essayID,))
            self.mysql.connection.commit()
            guidedInteractionList=cur.fetchall()
            guidedInteractionListContainer=fetchToDict(cur,guidedInteractionList,outputMany=True)
            cur.close()
            guidedInteractionList=guidedInteractionListContainer
        except OperationalError as e:
            print("error: "+str(e))
            print(e)

        #If no data exist, run _generateFirstInteraction
        if len(guidedInteractionList)==0:
            guidedInteractionList=self._generateFirstInteraction()
            #then save it to database
            try:
                newGuidedInteractionList=[]
                for guidedInteraction in guidedInteractionList:
                    cur=self.mysql.connection.cursor()
                    cur.execute(f"insert into cmguidedinteraction (essayID,question) values (%s,%s)",(essayID,guidedInteraction["question"]),)
                    cur.execute("SELECT LAST_INSERT_ID()")
                    newID = cur.fetchone()[0]
                    self.mysql.connection.commit()
                    cur.close()
                    newguidedInteraction={"guidedInteractionID":newID,"question":guidedInteraction["question"],"answer":None}
                    newGuidedInteractionList.append(newguidedInteraction)

                guidedInteractionList=newGuidedInteractionList
            except OperationalError as e:
                print("error: "+str(e))
                print(e)
                

        
        #make the objects
        for guidedInteraction in guidedInteractionList:
            self.guidedInteractions[guidedInteraction["guidedInteractionID"]]=cmGuidedInteractionClass(guidedInteraction["guidedInteractionID"],guidedInteraction["question"],guidedInteraction["answer"],self.mysql)

        
        return guidedInteractionList




class cmGuidedInteractionClass:
    def __init__(self,guidedInteractionID,question=None,answer=None,mysql=None):
        self.guidedInteractionID=guidedInteractionID
        self.question=question
        if question is None:
            pass
        self.answer=answer
        self.mysql=mysql

    def _saveAnswer(self):

        #save it to database
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"update cmguidedinteraction set answer=%s where guidedInteractionID=%s",(self.answer,self.guidedInteractionID),)
            self.mysql.connection.commit()
            cur.close()

        except OperationalError as e:
                print("error: "+str(e))
                print(e)
       
        return Response(status=204)
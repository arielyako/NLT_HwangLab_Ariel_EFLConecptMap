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
import json
from openai import OpenAI
from itertools import groupby


class noteClass:
    def __init__(self):
        self.mysql=current_app.config["database"]
        self.expertEssay=cmExpertEssayClass()
        self.expertEssay._new_load()
        self.noteID=None
        self.sectionIDs=None
    
    def registerSection(self):
        values = [(self.noteID, subtitle) for subtitle in self.expertEssay.subtitles]
        try:
            cur=self.mysql.connection.cursor()
            cur.executemany(f"insert into smartnotesection (noteID,noteSectionName) values (%s,%s)",(values))
            self.mysql.connection.commit()
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
            print(e)

    def getSectionIDs(self):
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select noteSectionID,noteSectionName from smartnotesection where noteID=%s",(self.noteID,))
            sections=cur.fetchall()
            sectionsContainer=fetchToDict(cur,sections,outputMany=True)
            cur.close()
            sections=sectionsContainer
            self.sectionIDs=[{section["noteSectionID"]:section["noteSectionName"]} for section in sections]
            print(self.sectionIDs)
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
    
    def getFreeNotes(self):
        sectionIDs=tuple([list(id.keys())[0] for id in self.sectionIDs])
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select noteSectionID,freeNoteContent from freenote where noteSectionID in %s",(sectionIDs,))
            freeNotes=cur.fetchall()
            freeNoteContainer=fetchToDict(cur,freeNotes,outputMany=True)
            cur.close()
            freeNotes=freeNoteContainer
            return freeNotes
        except OperationalError as e:
            print("error: "+str(e))
            print(e)

    def getAINotes(self):
        sectionIDs=tuple([list(id.keys())[0] for id in self.sectionIDs])
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select * from ainote where noteSectionID in %s",(sectionIDs,))
            AINotes=cur.fetchall()
            AINotesContainer=fetchToDict(cur,AINotes,outputMany=True)
            cur.close()
            AINotes=AINotesContainer

            #group by the note section ID
            AINotes=[{noteSectionID:list(group)} for noteSectionID, group in groupby(AINotes, key=lambda x: x['noteSectionID'])]
            #removing noteSectionID key
            for AINote in AINotes:
                for qac in list(AINote.values())[0]:
                    qac.pop('noteSectionID')
            
            return AINotes
        except OperationalError as e:
            print("error: "+str(e))
            print(e)

    def generateQuestions(self):
        #merge the essay content
        merged_essay="\n".join(self.expertEssay.expertEssayContent)

        #specify the json format
        json_format=[{"id":list(section.keys())[0],"subtitle":list(section.values())[0],"question":[]} for section in self.sectionIDs]
        json_format=json.dumps(json_format)
        json_format
        
        #prompt
        prompt=f"""
                    given this essay by EFL learners: {merged_essay} \n
                    Make questions to the learner about what can they improve their essay for each subtitle in terms of content. each question should be 1 sentence long. Make the question into json format and use double quote.
                    {json_format}
                    Each subtitle should contain 3 questions.
                """
        client = OpenAI(
        base_url = configFile.nvidiaConfig["baseURL"],
        api_key = configFile.nvidiaConfig["nvidiaKey"]
        )

        completion = client.chat.completions.create(
            model="meta/llama3-70b-instruct",
            messages=[{"role":"user","content":prompt}],
            temperature=0.21,
            top_p=1,
            max_tokens=1024,
            stream=True
        )

        output=""
        for chunk in completion:
            if chunk.choices[0].delta.content is not None:
                output+=chunk.choices[0].delta.content

        # Find the start and end of the JSON string
        start = output.find('[')
        end = output.rfind(']') + 1

        # Extract the JSON string
        json_string = output[start:end]
        questions=json.loads(json_string)
        
        #insert to database
        values=[]
        for question in questions:
            for questionString in question["question"]:
                values.append((question["id"],questionString))

        try:
            cur=self.mysql.connection.cursor()
            cur.executemany(f"insert into ainote (noteSectionID,question) values (%s,%s)",(values))
            self.mysql.connection.commit()
            cur.close()
        except OperationalError as e:
            print("error: "+str(e))
            print(e)



    def _new_load(self): #insert note content
        #attempt load
        try:
            cur=self.mysql.connection.cursor()
            cur.execute(f"select noteID from smartnote where essayID=%s",(session["activeEssay_AIInteraction"],))
            self.mysql.connection.commit()
            smartNote=cur.fetchall()
            smartNoteContainer=fetchToDict(cur,smartNote,outputMany=False)
            cur.close()
            smartNote=smartNoteContainer #this only contain note ID
            
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
        
        if smartNote is None:
            #insert new instance of smartnote
            try:
                cur=self.mysql.connection.cursor()
                cur.execute(f"insert into smartnote (essayID) values (%s)",(session["activeEssay_AIInteraction"],))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.noteID = cur.fetchone()[0]
                self.mysql.connection.commit()
                cur.close()
            except OperationalError as e:
                print("error: "+str(e))
                print(e)
        else:
            self.noteID=smartNote["noteID"]

        
        #attempt to load section IDs
        self.getSectionIDs()
        if self.sectionIDs is None or len(self.sectionIDs)==0:
            self.registerSection()
            self.getSectionIDs()
        
        #attempt to load ai notes
        AINotes=self.getAINotes()
        if len(AINotes)==0 or AINotes is None:
            self.generateQuestions()
            AINotes=self.getAINotes()
        #attempt to load free notes
        freeNotes=self.getFreeNotes()
        freeNotesIDs=[item["noteSectionID"] for item in freeNotes]
        sectionIDs=[list(id.keys())[0] for id in self.sectionIDs]
        blankSectionFiller = [{'noteSectionID': id, 'freeNoteContent': None} for id in sectionIDs if id not in freeNotesIDs]
        freeNotes=freeNotes+blankSectionFiller
        

        # load all into 1 json
        # content=[{'sectionID':sectionID,'section':sectionName,'AINotes':AINote,"freeNote":freeNote} for sectionID,sectionName,AINote,freeNote in zip(self.)]
        content={}
        for section in self.sectionIDs:
            content[list(section.keys())[0]]={"subtitle":list(section.values())[0]}
        for AINote in AINotes:
            content[list(AINote.keys())[0]]["question"]=list(AINote.values())[0]

        for freeNote in freeNotes:
            content[freeNote["noteSectionID"]]["freeNote"]=freeNote["freeNoteContent"]
            

        
            


        temp=[{'subtitle': 'introduction',
        'question': [{"questionID":0,"question":'Can you provide more specific reasons why you think chicken satay is delicious?',"answer":""},
        {"questionID":1,"question":'How does chicken satay relate to Indonesian culture beyond just being a traditional food?',"answer":""},
        {"questionID":2,"question":'Is there a personal anecdote or memory that makes chicken satay special to you?',"answer":""}],"freeNote":None},
        {'subtitle': 'The Kerupuk and Chili Sauce',
        'question': [{"questionID":3,"question":'Can you describe the texture or flavor of lontong and how it complements the satay?',"answer":""},
        {"questionID":4,"question":'How does the crunchy texture of the crackers enhance the eating experience?',"answer":""},
        {"questionID":5,"question":'Are there other common pairings or complements to chicken satay in Indonesian cuisine?',"answer":""}],"freeNote":None},
        {'subtitle': 'The Satay Seller and His Store',
        'question': [{"questionID":6,"question":"What specific features of the satay seller's personality make them friendly?","answer":""},
        {"questionID":7,"question":'Can you describe the atmosphere or ambiance of the place near your dormitory?',"answer":""},
        {"questionID":8,"question":'How does the cheap price of the satay affect your experience or enjoyment of it?',"answer":""}],"freeNote":None},
        {'subtitle': 'The Chicken Satay and Lontong',
        'question': [{"questionID":9,"question":'Can you explain why the bamboo skewer is used instead of other materials?',"answer":""},
        {"questionID":10,"question":'How does the charcoal grill affect the flavor or texture of the chicken?',"answer":""},
        {"questionID":11,"question":'Are there any variations or regional differences in the way chicken satay is prepared?',"answer":""}],"freeNote":None},
        {'subtitle': 'conclusion',
        'question': [{"questionID":12,"question":'Can you summarize the main points or features of chicken satay that make it special?',"answer":""},
        {"questionID":13,"question":'How does chicken satay reflect or represent Indonesian culture or identity?',"answer":""},
        {"questionID":14,"question":"Is there a final thought or recommendation you'd like to leave the reader with?","answer":""}],"freeNote":None}]
        
        content=list(content.values())
        print(content)
        self.noteContent=content

    def _saveFreeNote(self,sectionID=None,freeNoteContent=None):
        #TODO: just make insert query to the database
        print(freeNoteContent)
        # try:
        #     cur=self.mysql.connection.cursor()
        #     cur.execute(f"insert into freenote (noteSectionID,freeNoteContent) values (%s)",(freeNoteContent,))
        #     self.mysql.connection.commit()
        #     cur.close()
        # except OperationalError as e:
        #     print("error: "+str(e))
        #     print(e)

    def _giveResponse(self,questionID,answer):
        #save the answer to database
        
        #TODO: delete this later
        print(f"question ID: {questionID}")
        print(f"answer: {answer}")
        import random
        import string
        response=''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(12))
        response="answer received by backend. recieve code: "+response
        print(f"response: {response}")

        #TODO: create a function to get the answer from questionID

        # #actual response
        # #put QnA pair into json
        # json_answer={"question":question,"answer":answer}
        # json_answer=json.dumps(json_answer)

        # #prompt
        # prompt=f"""
        #     given this question and answer pair from the EFL learners in json format:
        #     {json_answer}
        #     give a short response for it. State your aggreement and give input to improve their idea. You can disagree if the answer is not satisfying.
        # """

        # client = OpenAI(
        # base_url = configFile.nvidiaConfig["baseURL"],
        # api_key = configFile.nvidiaConfig["nvidiaKey"]
        # )

        # completion = client.chat.completions.create(
        #     model="meta/llama3-70b-instruct",
        #     messages=[{"role":"user","content":prompt}],
        #     temperature=0.5,
        #     top_p=1,
        #     max_tokens=33,
        #     stream=True
        # )   

        # output=""
        # for chunk in completion:
        #     if chunk.choices[0].delta.content is not None:
        #         output+=chunk.choices[0].delta.content

        # print(output)

        return response
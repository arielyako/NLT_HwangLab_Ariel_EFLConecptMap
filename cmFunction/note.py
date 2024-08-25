from cmFunction import configFile
from flask import Response, current_app,session, jsonify
import warnings
warnings.filterwarnings('ignore')
from langchain.prompts import ChatPromptTemplate,PromptTemplate
from langchain.chains import LLMChain, SequentialChain

from cmFunction.expertEssay import cmExpertEssayClass
from cmFunction.conceptMap import conceptMapClass,expertConceptMapClass

from cmFunction.commonFunction import fetchToDict, errorHandler, remove_keys_from_dict
from MySQLdb._exceptions import OperationalError
import json
from openai import OpenAI
from itertools import groupby



class noteClass:
    def __init__(self):
        self.expertEssay=cmExpertEssayClass()
        self.noteID=None 
        self.sectionIDs=None
    
    def registerSection(self):
        self.expertEssay._new_load()
        values = [(self.noteID, subtitle) for subtitle in self.expertEssay.subtitles]

        cur=current_app.config["database"].connection.cursor()
        cur.executemany(f"insert into smartnotesection (noteID,noteSectionName) values (%s,%s)",(values))
        current_app.config["database"].connection.commit()
        cur.close()


    def getSectionIDs(self):

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"select noteSectionID,noteSectionName from smartnotesection where noteID=%s",(self.noteID,))
        sections=cur.fetchall()
        sectionsContainer=fetchToDict(cur,sections,outputMany=True)
        cur.close()
        sections=sectionsContainer
        self.sectionIDs=[{section["noteSectionID"]:section["noteSectionName"]} for section in sections]

    def getFreeNotes(self):
        sectionIDs=tuple([list(id.keys())[0] for id in self.sectionIDs])

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"select noteSectionID,freeNoteContent from freenote where noteSectionID in %s",(sectionIDs,))
        freeNotes=cur.fetchall()
        freeNoteContainer=fetchToDict(cur,freeNotes,outputMany=True)
        cur.close()
        freeNotes=freeNoteContainer

        for freeNote in freeNotes:
            if freeNote["freeNoteContent"] is not None:
                try:
                    freeNote["freeNoteContent"]=json.loads(freeNote["freeNoteContent"])
                except Exception as e:
                    print(str(e))
                    freeNote["freeNoteContent"]=None

        if len(freeNotes)<len(self.sectionIDs) or freeNotes is None:
            noteSectionIDs=[item["noteSectionID"] for item in freeNotes]
            sectionIDs=[list(id.keys())[0] for id in self.sectionIDs]
            missingIDs=[(sectionID,) for sectionID in sectionIDs if sectionID not in noteSectionIDs]
            self.generateFreeNotes(missingIDs)
            return self.getFreeNotes()
        else:
            return freeNotes
        


    def generateFreeNotes(self,values):

        print(values)
        cur=current_app.config["database"].connection.cursor()
        cur.executemany(f"insert into freenote (noteSectionID) values (%s)",(values))
        current_app.config["database"].connection.commit()
        cur.close()


    def getAINotes(self):
        sectionIDs=tuple([list(id.keys())[0] for id in self.sectionIDs])

        cur=current_app.config["database"].connection.cursor()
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


    def generateQuestions(self):
        #merge the essay content
        self.expertEssay._new_load()
        merged_essay="\n".join(self.expertEssay.expertEssayContent)

        #specify the json format
        json_format=[{"id":list(section.keys())[0],"subtitle":list(section.values())[0],"question":[]} for section in self.sectionIDs]
        json_format=json.dumps(json_format)
        
        #prompt
        prompt=f"""
                    given this essay by EFL learners: {merged_essay} \n
                    Make questions to the learner about what can they improve their essay for each subtitle in terms of content. each question should be 1 sentence long. Make the question into json format and use double quote.
                    {json_format}
                    Each subtitle should contain 3 questions.
                """
        client = OpenAI(
        base_url = configFile.LLMConfig["baseURL"],
        api_key = configFile.LLMConfig["APIKey"]
        )

        completion = client.chat.completions.create(
            model=configFile.LLMConfig["model"],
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


        cur=current_app.config["database"].connection.cursor()
        cur.executemany(f"insert into ainote (noteSectionID,question) values (%s,%s)",(values))
        current_app.config["database"].connection.commit()
        cur.close()


    def generateQuestions_ConceptMap(self):
        studentConceptMap=conceptMapClass()
        studentConceptMap._new_load()
        expertConceptMap=expertConceptMapClass()
        expertConceptMap._new_load()
        
        studentConceptMapData=remove_keys_from_dict(studentConceptMap.mapData, ["id","color"])
        expertConceptMapData=remove_keys_from_dict(expertConceptMap.mapData, ["id","color"])

        studentConceptMapInput=json.dumps(studentConceptMapData)
        expertConceptMapInput=json.dumps(expertConceptMapData)

        json_format=[{"id":list(section.keys())[0],"subtitle":list(section.values())[0],"question":[]} for section in self.sectionIDs]
        json_format=json.dumps(json_format)

        prompt=f"""
We are going to use concept map to inspire essay writing.
The student has this concept map written in json: {studentConceptMapInput}
We also have teacher generated concept map written in json: {expertConceptMapInput}
each node's name is a concept.
The students need to improve their essay by:
1) including some concepts from teacher concept map that was not present in student concept map.
2) reuse concept from student concept map in the proper subtitle.
3) detail certain concept in the subtitle by using other concept.

We are going to make the suggestion in form of question for each subtitle.
You need to follow this json format to give feedback:
{json_format}`Each subtitle should contain 3 feedback."""
        
        client = OpenAI(
            base_url = configFile.LLMConfig["baseURL"],
            api_key = configFile.LLMConfig["APIKey"]
        )
        
        response = client.chat.completions.create(
            model=configFile.LLMConfig["model"],
            messages=[
            {"role": "system", "content": "You are a professional english teacher in South East Asian teaching how to write simple essay."},
            {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            top_p=1,
            max_tokens=1024,
            stream=True
        )

        output=""
        for chunk in response:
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


        cur=current_app.config["database"].connection.cursor()
        cur.executemany(f"insert into ainote (noteSectionID,question) values (%s,%s)",(values))
        current_app.config["database"].connection.commit()
        cur.close()


    def _new_load(self): #insert note content
        #attempt load
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select noteID from smartnote where essayID=%s",(session["activeEssay_AIInteraction"],))
            current_app.config["database"].connection.commit()
            smartNote=cur.fetchall()
            smartNoteContainer=fetchToDict(cur,smartNote,outputMany=False)
            cur.close()
            smartNote=smartNoteContainer #this only contain note ID
        
            if smartNote is None:
                #insert new instance of smartnote
                cur=current_app.config["database"].connection.cursor()
                cur.execute(f"insert into smartnote (essayID) values (%s)",(session["activeEssay_AIInteraction"],))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.noteID = cur.fetchone()[0]
                current_app.config["database"].connection.commit()
                cur.close()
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
                self.generateQuestions_ConceptMap()
                AINotes=self.getAINotes()

            #attempt to load free notes
            freeNotes=self.getFreeNotes()
            # if len(freeNotes)<len(self.sectionIDs) or freeNotes is None:
            #     noteSectionIDs=[item["noteSectionID"] for item in freeNotes]
            #     sectionIDs=[list(id.keys())[0] for id in self.sectionIDs]
            #     missingIDs=[(sectionID,) for sectionID in sectionIDs if sectionID not in noteSectionIDs]
            #     self.generateFreeNotes(missingIDs)
            #     freeNotes=self.getFreeNotes()


            # freeNotesIDs=[item["noteSectionID"] for item in freeNotes]
            # sectionIDs=[list(id.keys())[0] for id in self.sectionIDs]
            # blankSectionFiller = [{'noteSectionID': id, 'freeNoteContent': None} for id in sectionIDs if id not in freeNotesIDs]
            # freeNotes=freeNotes+blankSectionFiller
            

            # load all into 1 json
            # content=[{'sectionID':sectionID,'section':sectionName,'AINotes':AINote,"freeNote":freeNote} for sectionID,sectionName,AINote,freeNote in zip(self.)]
            content={}
            for section in self.sectionIDs:
                content[list(section.keys())[0]]={"subtitle":list(section.values())[0]}
            for AINote in AINotes:
                content[list(AINote.keys())[0]]["question"]=list(AINote.values())[0]

            for freeNote in freeNotes:
                content[freeNote["noteSectionID"]]["freeNote"]=freeNote["freeNoteContent"]
            
            # content=list(content.values())
            print(content)
            self.noteContent=content
            return jsonify(json.dumps(self.noteContent))
        
        except Exception as e:
            return errorHandler(e)

    def _saveFreeNote(self,sectionID=None,freeNoteContent=None):
        #TODO: just make insert query to the database
        try:
            print(sectionID)
            print(freeNoteContent)

            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"update freenote set freeNoteContent=%s where noteSectionID=%s",(freeNoteContent,sectionID,))
            current_app.config["database"].connection.commit()
            cur.close()
    
            return Response(status=204)
        except OperationalError as e:
            return errorHandler(e)

    def _giveResponse(self,questionID,answer):
        try:
            #save the answer to database

            #put QnA pair into json
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select question from AInote where questionID=%s",(questionID,))
            queryResult=cur.fetchone()
            
            question=queryResult[0]

            json_answer={"question":question,"answer":answer}
            json_answer=json.dumps(json_answer)

            #prompt
            prompt=f"""
                given this question and answer pair from the EFL learners in json format:
                {json_answer}
                give a short response for it. State your aggreement and give input to improve their idea. You can disagree if the answer is not satisfying.
            """
            #generate the response
            client = OpenAI(
            base_url = configFile.LLMConfig["baseURL"],
            api_key = configFile.LLMConfig["APIKey"]
            )

            completion = client.chat.completions.create(
                model=configFile.LLMConfig["model"],
                messages=[{"role":"user","content":prompt}],
                temperature=0.5,
                top_p=1,
                max_tokens=100,
                stream=True
            )   

            output=""
            for chunk in completion:
                if chunk.choices[0].delta.content is not None:
                    output+=chunk.choices[0].delta.content

            response=output

            #save student's answer and response to the database
            cur.execute(f"update ainote set answer=%s, response=%s where questionID=%s",(answer,response,questionID,))
            current_app.config["database"].connection.commit()

            cur.close()

            return jsonify({"response":response})
        except Exception as e:
            return errorHandler(e)
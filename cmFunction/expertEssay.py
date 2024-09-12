from cmFunction import configFile

from flask import session, current_app, Response
import warnings
warnings.filterwarnings('ignore')
from langchain.prompts import ChatPromptTemplate,PromptTemplate
from langchain.chains import LLMChain, SequentialChain
import datetime
from cmFunction.essay import cmEssayClass

from cmFunction.commonFunction import fetchToDict 

from langchain_openai import ChatOpenAI
from MySQLdb._exceptions import OperationalError
import json

from openai import OpenAI

class cmExpertEssayClass:
    def __init__(self,**kwargs):
        self.expertEssayContent=None
        if "expertEssayID" in kwargs:
            self.expertEssayID=kwargs["expertEssayID"]
        else:
            self.expertEssayID=None

        if "essayID" in kwargs:
            # self.referenceEssayID=kwargs["essayID"]
            self.referenceEssay=cmEssayClass(essayID=kwargs["essayID"])
        elif "activeEssay_AIInteraction" in session:
            # self.referenceEssayID=session["activeEssay_AIInteraction"]
            self.referenceEssay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
        else:
            self.referenceEssay=None

    def _generateExpertEssay_llama3(self):
        self.referenceEssay._load()

        essayTitle=self.referenceEssay.essayTitle

        essayTopicCode=self.referenceEssay.essayTopic
        essayTopic= configFile.experimentalConfig["topics"][essayTopicCode]["topicName"]
        pictureContext=[]
        for photo in self.referenceEssay.album.photos.values():
            if photo.photoDescription_byStudent:
                pictureContext.append(photo.photoDescription_byStudent)
            else:    
                pictureContext.append(photo.photoDescription_byModel)

        pictureContext=json.dumps(pictureContext)
        jsonFormat="""[{"subtitle":"introduction","explanation":"your explanation","paragraphContent":"your paragraph content"},{"subtitle":"your subtitles","explanation":"your explanation","paragraphContent":"your paragraph content"},...,{"subtitle":"conclusion","explanation":"your explanation","paragraphContent":"your paragraph content"}]"""
        # jsonFormat=json.dumps(jsonFormat)
                
        prompt=f"""let's make an good essay for the example to EFL learners who are about to learn how to write an essay.
The learner wants to make 400 words essay titled {essayTitle}.
the main theme of the essay is about {essayTopic}.
There are few context that should be followed not in ordered list: {pictureContext}
please create the essay with this JSON format: {jsonFormat}
note that the essay should consist of 5 to 6 paragraphs. You need to think the content between introduction and conclusion. Please arrange the context in an order to make the essay look professional. You are allowed to combine some context into a paragraph if there are too many contexts."""

        client = OpenAI(
        base_url = configFile.LLMConfig["baseURL"],
        api_key = configFile.LLMConfig["APIKey"]
        )

        completion = client.chat.completions.create(
            model=configFile.LLMConfig["model"],
            messages=[{"role":"user","content":prompt}],
            temperature=0.6,
            top_p=1,
            max_tokens=2048,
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
        expertEssayStructure=json.loads(json_string)

        subtitles=[expertEssayComponent["subtitle"] for expertEssayComponent in expertEssayStructure]
        info=[expertEssayComponent["explanation"] for expertEssayComponent in expertEssayStructure]
        expertEssayContent=[expertEssayComponent["paragraphContent"] for expertEssayComponent in expertEssayStructure]

        return subtitles,info,expertEssayContent

    def _generateExpertEssay_langChain(self):
    
        essayTopic=self.referenceEssay.essayTitle
        pictureContext=[]
        for photo in self.referenceEssay.album.photos.values():
            if photo.photoDescription_byStudent:
                pictureContext.append(photo.photoDescription_byStudent)
            else:    
                pictureContext.append(photo.photoDescription_byModel)

    
        # structurePromptTemplate ="""
        # You are a high school english teacher teaching students in a country where English is not the primary language /
        # You will teach them how to write short descriptive essay with good structure. You are about to provide an example simple essay with the topic about {topic} /
        # You will give them outline of what should they explain in each paragraph with one sentence of main idea /
        # You should give your response in a numbered list. or example: 1. introduction: your short explanation, 2. body paragraph 1: your short explanation, and so on until the conclusion"""

        structurePromptTemplate ="""
        You are a high school english teacher teaching students in a country where English is not the primary language /
        You will teach them how to write short descriptive essay around 4-5 paragraphs and 400 words. You are about to provide an example simple essay with the topic about {topic} /
        You also have to follow this not ordered context: {context} /
        You should order the context as good as possible /
        You need to make a subtitle of each paragraphs /
        You also need to give an idea of what should they explain in each paragraph in 1 sentence /
        
        You should give your response in a numbered list in this format/
        1. introduction: explanation in 1 sentence only, 2. subtitle: explanation in 1 sentence only, and so on until the conclusion"""
        
        # expertEssayTemplate="""
        # write around 400 words essay with this structure {structure}. You also have to follow this context: {context}
        # and include the vocabularies mentioned in that context"""

        expertEssayTemplate="""
        write around 400 words essay with this structure {structure}. You also have to follow this unordered context: {context}
        You should order the context as good as possible
        and include the vocabularies mentioned in that context"""
        
        
        chain1 = LLMChain(llm=ChatOpenAI(openai_api_key=configFile.LLMConfig["APIKey"],temperature=0,model=configFile.LLMConfig["model"]), prompt=ChatPromptTemplate.from_template(structurePromptTemplate),output_key="structure")
        chain2 = LLMChain(llm=ChatOpenAI(openai_api_key=configFile.LLMConfig["APIKey"],temperature=0,model=configFile.LLMConfig["model"]), prompt=ChatPromptTemplate.from_template(expertEssayTemplate),output_key="expertEssay")
        
        inputToGPT = {"topic":essayTopic,"context":pictureContext}
        allChain=SequentialChain(chains=[chain1,chain2],input_variables=["topic","context"],output_variables=["structure","expertEssay"])
        outputFromGPT = allChain(inputToGPT)
        
        return outputFromGPT

    def _loadReferenceEssay(self,essayID):
        self.referenceEssay=cmEssayClass(essayID=essayID)
        self.referenceEssay._load()
 
    def outputParser(self,LLMOutput):
        # LLMOutput=self.testOutput #delete this later
        structure=LLMOutput["structure"]
        expertContent=LLMOutput["expertEssay"]

        # parsedOutput = []

        # #process structure
        # structureItems = structure.split("\n")
        # for structureItem in structureItems:
        #     subtitle, explanation = structureItem.split(": ", 1)
        #     subtitle = subtitle.split(". ", 1)[1]
        #     parsedOutput.append({"subtitle": subtitle, "explanation": explanation})
        
        # #process expertEssay to the structured output
        # expertContentItems=expertContent.split("\n\n")
        # expertContentItems=expertContentItems[1::2]
        # for i,(structure, expertContentItem) in enumerate(zip(parsedOutput,expertContentItems)):
        #     structure["expertParagraphContent"]=expertContentItem
        #     parsedOutput[i]=structure

        subtitles=[]
        info=[]
        expertEssayContent=[]

        structureItems = structure.split("\n")
        for structureItem in structureItems:
            subtitle, explanation = structureItem.split(": ", 1)
            subtitle = subtitle.split(". ", 1)[1]
            subtitles.append(subtitle)
            info.append(explanation)

        expertContentItems=expertContent.split("\n\n")
        expertContentItems=expertContentItems[1::2]


        return subtitles,info,expertContentItems

    def _new_load(self,):
        #query the database
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from cmexpertessay where essayID=%s",(self.referenceEssay.essayID,))
            current_app.config['database'].connection.commit()
            expertEssay=cur.fetchall()
            expertEssayContainer=fetchToDict(cur,expertEssay,outputMany=False)
            cur.close()
            expertEssay=expertEssayContainer
        
            self.referenceEssay._load()
            #if there is no, do generation function
            if expertEssay is None:
                #specify which function to be used to generate the expert essay
                expertEssayGenerator=self._generateExpertEssay_llama3

                #assigning variables
                subtitles,info,expertEssayContent=expertEssayGenerator()

                cur=current_app.config['database'].connection.cursor()
                cur.execute(f"insert into cmexpertessay (essayID,subtitles,info,expertEssayContent) values(%s,%s,%s,%s);",(self.referenceEssay.essayID,json.dumps(subtitles),json.dumps(info),json.dumps(expertEssayContent),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                expertEssayID = cur.fetchone()[0]
                #TODO: save info to nodeInfo
                current_app.config['database'].connection.commit()
                cur.close()
                # return parsedStructure

                # return expertEssay["expertEssayContent"].replace("\\n","<br><br>")
            else:
                expertEssayContent=json.loads(expertEssay["expertEssayContent"])
                expertEssayID=expertEssay["expertEssayID"]
                subtitles=json.loads(expertEssay["subtitles"])
                info=json.loads(expertEssay["info"]) if expertEssay["info"] else None
            
            #register the value
            self.expertEssayContent=expertEssayContent
            self.expertEssayID=expertEssayID
            self.subtitles=subtitles
            self.info=info

            return Response(status=204)

        except Exception as e:
            print("error: "+str(e))
            return 500
        # print(self.expertEssayID)

        


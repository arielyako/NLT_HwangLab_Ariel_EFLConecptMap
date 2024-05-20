from cmFunction import configFile

from flask import session, current_app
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
            self.referenceEssay._load()
        elif "activeEssay_AIInteraction" in session:
            # self.referenceEssayID=session["activeEssay_AIInteraction"]
            self.referenceEssay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
            self.referenceEssay._load()
        else:
            self.referenceEssay=None

        self.mysql=current_app.config['database']
        self.llm = ChatOpenAI(openai_api_key=configFile.openAIConfig["openAIKey"],temperature=0,model="gpt-4")

        #TODO: delete this later
        self.testOutput={
                    "context": [
                        "there is a bowl of noodles with meat and vegetables in it",
                        "there is a bowl of green tea with a spoon on a plate",
                        "there is a red bowl of soup with meat and vegetables"
                    ],
                    "expertEssay": "Introduction\n\nThe culinary world is a vast universe of flavors, textures, and experiences. Among the myriad of dishes and cuisines, my favorite food hails from the heart of Japan, served in the cozy ambiance of Kura Sushi. The restaurant offers a delightful array of dishes, but my heart is particularly captivated by a bowl of noodles with meat and vegetables, a bowl of green tea, and a red bowl of soup with meat and vegetables.\n\nThe Noodle Bowl\n\nThe noodle bowl at Kura Sushi is a symphony of flavors and textures. The noodles, cooked to perfection, are soft yet firm, providing a satisfying chewiness. The meat, tender and succulent, melts in your mouth, while the vegetables add a refreshing crunch. The dish is visually appealing, with the vibrant colors of the vegetables contrasting beautifully against the earthy tones of the noodles and meat. The taste is a harmonious blend of savory, sweet, and umami, making it an irresistible delight. This noodle bowl is my favorite because it offers a complete, balanced meal in one dish, satisfying both the palate and the stomach.\n\nThe Green Tea\n\nAccompanying the noodle bowl is a bowl of green tea, served with a spoon on a plate. The green tea is more than just a beverage; it is an integral part of the meal. Its unique flavor, a delicate balance of bitterness and sweetness, cleanses the palate, preparing it for the next bite of food. The warmth of the tea soothes the body, enhancing the overall dining experience. The spoon on the plate is a thoughtful touch, allowing one to control the amount of tea consumed in each sip.\n\nThe Red Soup\n\nThe meal is rounded off with a red bowl of soup with meat and vegetables. The soup, rich and hearty, is a comforting end to the meal. The meat and vegetables in the soup are cooked to perfection, their flavors seeping into the broth, creating a taste that is both robust and nuanced. The soup complements the noodle bowl and the green tea, tying the meal together with its warmth and depth of flavor.\n\nConclusion\n\nIn conclusion, my love for the dishes at Kura Sushi is not just about their taste. It is about the experience they offer, the balance they bring to the meal, and the satisfaction they provide. The noodle bowl, the green tea, and the red soup, each with their unique flavors and textures, come together to create a meal that is more than just food. It is a culinary journey, a gastronomic adventure, and that is why Kura Sushi is my favorite place to eat.",
                    "structure": "1. Introduction: Introduce the topic of the essay, which is about my favorite food in Kura Sushi.\n2. The Noodle Bowl: Describe the bowl of noodles with meat and vegetables, focusing on its appearance, taste, and why it's your favorite.\n3. The Green Tea: Discuss the bowl of green tea with a spoon on a plate, explaining its role in the meal and its unique flavor.\n4. The Red Soup: Describe the red bowl of soup with meat and vegetables, emphasizing its rich taste and how it complements the other dishes.\n5. Conclusion: Summarize your love for these dishes at Kura Sushi and why they make it your favorite place to eat.",
                    "topic": "my favorite food in kura sushi"
                }

    def _generateExpertEssay(self):
    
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
        You also have to follow this context: {context} /
        You need to make a subtitle of each paragraphs /
        You also need to give an idea of what should they explain in each paragraph in 1 sentence /
        
        You should give your response in a numbered list in this format/
        1. introduction: explanation in 1 sentence only, 2. subtitle: explanation in 1 sentence only, and so on until the conclusion"""
        
        # expertEssayTemplate="""
        # write around 400 words essay with this structure {structure}. You also have to follow this context: {context}
        # and include the vocabularies mentioned in that context"""

        expertEssayTemplate="""
        write around 400 words essay with this structure {structure}. You also have to follow this context: {context}
        and include the vocabularies mentioned in that context"""
        
        
        chain1 = LLMChain(llm=self.llm, prompt=ChatPromptTemplate.from_template(structurePromptTemplate),output_key="structure")
        chain2 = LLMChain(llm=self.llm, prompt=ChatPromptTemplate.from_template(expertEssayTemplate),output_key="expertEssay")
        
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
            cur=self.mysql.connection.cursor()
            cur.execute(f"select * from cmexpertessay where essayID=%s",(self.referenceEssay.essayID,))
            self.mysql.connection.commit()
            expertEssay=cur.fetchall()
            expertEssayContainer=fetchToDict(cur,expertEssay,outputMany=False)
            cur.close()
            expertEssay=expertEssayContainer
        except OperationalError as e:
            print("error: "+str(e))

        #if there is no, do generation function
        if expertEssay is None:
            structure=self._generateExpertEssay() #TODO: use this instead
            # structure=self.testOutput #TODO: delete this later
            subtitles,info,expertEssayContent=self.outputParser(structure)
            # print(subtitles,info,expertEssayContent)

            # save to database
            try:
                cur=self.mysql.connection.cursor()
                cur.execute(f"insert into cmexpertessay (essayID,subtitles,info,expertEssayContent) values(%s,%s,%s,%s);",(self.referenceEssay.essayID,json.dumps(subtitles),json.dumps(info),json.dumps(expertEssayContent),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                expertEssayID = cur.fetchone()[0]
                #TODO: save info to nodeInfo
                self.mysql.connection.commit()
                cur.close()
            # return parsedStructure
            except OperationalError as e:
                print("error: "+str(e))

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
        # print(self.expertEssayID)

        


from cmFunction import configFile

import warnings
warnings.filterwarnings('ignore')
from langchain.prompts import ChatPromptTemplate,PromptTemplate
from langchain.chains import LLMChain, SequentialChain
import datetime
from cmFunction.essay import cmEssayClass

from langchain_openai import ChatOpenAI


class cmExpertEssay:
    def __init__(self,mysql=None):
        self.expertEssayID=None
        self.referenceEssay=None
        self.content=None

        self.mysql=mysql
        self.llm = ChatOpenAI(openai_api_key=configFile.openAIConfig["openAIKey"],temperature=0,model="gpt-4")

    def _generateExpertEssay(self):
    
        essayTopic=self.referenceEssay.essayTitle
        pictureContext=[]
        for photo in self.referenceEssay.album.photos.values():
            if photo.photoDescription_byStudent:
                pictureContext.append(photo.photoDescription_byStudent)
            else:    
                pictureContext.append(photo.photoDescription_byModel)

    
        structurePromptTemplate ="""
        You are a high school english teacher teaching students in a country where English is not the primary language /
        You will teach them how to write short descriptive essay with good structure. You are about to provide an example simple essay with the topic about {topic} /
        You will give them outline of what should they explain in each paragraph with one sentence of main idea /
        You should give your response in a numbered list. or example: 1. introduction: your short explanation, 2. body paragraph 1: your short explanation, and so on until the conclusion"""
        
        expertEssayTemplate="""
        write around 400 words essay with this structure {structure}. You also have to follow this context: {context}
        and include the vocabularies mentioned in that context"""
        
        
        chain1 = LLMChain(llm=self.llm, prompt=ChatPromptTemplate.from_template(structurePromptTemplate),output_key="structure")
        chain2 = LLMChain(llm=self.llm, prompt=ChatPromptTemplate.from_template(expertEssayTemplate),output_key="expertEssay")
        
        inputToGPT = {"topic":essayTopic,"context":pictureContext}
        allChain=SequentialChain(chains=[chain1,chain2],input_variables=["topic","context"],output_variables=["structure","expertEssay"])
        outputFromGPT = allChain(inputToGPT)
        
        return outputFromGPT

    def _loadEssay(self,essayID):
        self.referenceEssay=cmEssayClass(self.mysql)
from cmFunction import configFile
from flask import Response,current_app,session,jsonify
import warnings
warnings.filterwarnings('ignore')
import json
from cmFunction.commonFunction import fetchToDict, errorHandler
from MySQLdb._exceptions import OperationalError
from cmFunction.expertEssay import cmExpertEssayClass
from cmFunction.essay import cmEssayClass
from cmFunction import configFile
from openai import OpenAI

def addIDs(json,prefix=None):
    currentID=prefix
    def addIDs_handler(json,currentID):
        json["id"]=currentID
        if "children" in json:
            curID=1
            for child in json["children"]:
                currentID=json["id"]+"-"+str(curID)
                addIDs_handler(child,currentID)
                curID=curID+1
        return json
    return addIDs_handler(json,currentID)

def giveColors(json):
    colors = ["#3c91b5", "#712f80", "#61a4ad", "#d99055", "#e6194b", "#f58231", "#ffe119", "#bfef45", "#3cb44b", "#42d4f4", "#4363d8", "#911eb4", "#f032e6", "#a9a9a9"]
    json["color"]="#3cb55c"
    for idx,child in enumerate(json["children"]):
        child["color"]=colors[idx]
    return json

class conceptMapClass:
    def __init__(self):
        self.mapID=None
        self.essay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
        
    def generateMap(self):
        self.essay._load()
        # prompt=f"""based on this essay:
        # {self.essay.essayContent}
        # make a json for d3js colapsible tree layout.
        # Follow these requirements:
        # The root should be {self.essay.essayTitle}. The children should be each paragraph's one short main idea. The grandchildren should represent the concept in each paragraph. And the nodes should have more node children. The concept should be a noun, adjective, subject, or compound. Output json only.
        # """

        example="""{"name" : root , children : [{"name" : paragraph 1 main idea, "children" : [...]} , {"name" : paragraph 2 main idea , "children" : [...]} , ...]}"""

        prompt=f"""make a json for d3js colapsible tree layout from an essay.
        
        Follow these requirements:
        
        The root should be {self.essay.essayTitle}. The children should be each paragraph's one short main idea. The grandchildren should represent the concept in each paragraph. And the nodes should have more node children. The concept should be a noun, adjective, subject, or compound. Output json only. Do not make more children than the number of paragraph. this is the format example:
        
        {example}
        
        this is the essay:
        {self.essay.essayContent}
        """

        client = OpenAI(
        base_url = configFile.LLMConfig["baseURL"],
        api_key = configFile.LLMConfig["APIKey"]
        )

        completion = client.chat.completions.create(
        model=configFile.LLMConfig["model"],
        messages=[{"role":"user","content":prompt}],
        temperature=0.00,
        top_p=1,
        max_tokens=1024,
        stream=True,
        frequency_penalty=0,
        presence_penalty=0
        )
        output=""
        for chunk in completion:
            if chunk.choices[0].delta.content is not None:
                output+=chunk.choices[0].delta.content
        
        # print(output)

        # Find the start and end of the JSON string
        start = output.find('{')
        end = output.rfind('}') + 1

        # Extract the JSON string
        json_string = output[start:end]
        print(json_string)

        # Convert the JSON string to a Python dictionary
        mapData = json.loads(json_string)
        mapData=addIDs(mapData,"s")
        mapData=giveColors(mapData)
        return mapData

    def _new_load(self):
        #query the database
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select mapID,mapData from cmmain where essayID=%s",(self.essay.essayID,))
            current_app.config["database"].connection.commit()
            conceptMap=cur.fetchall()
            conceptMapContainer=fetchToDict(cur,conceptMap,outputMany=False)
            cur.close()
            conceptMap=conceptMapContainer
        
            #generate if not found in database
            if conceptMap is None:
                self.mapData=self.generateMap()
                # save to database

                cur=current_app.config["database"].connection.cursor()
                cur.execute(f"insert into cmmain (essayID,mapData) values(%s,%s);",(self.essay.essayID,json.dumps(self.mapData),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.mapID = cur.fetchone()[0]
                #TODO: save info to nodeInfo
                current_app.config["database"].connection.commit()
                cur.close()

            else:
                self.mapID=conceptMap["mapID"]
                self.mapData=json.loads(conceptMap["mapData"])

            
            self.essay._changeStatus("mapped")
            return jsonify({'conceptMap':json.dumps(self.mapData)})
        except Exception as e:
            return errorHandler(e)
        
    

class expertConceptMapClass:
    def __init__(self,node=None):
        self.mapID=None
        self.node=None
        
        self.expertEssay=cmExpertEssayClass(essayID=session["activeEssay_AIInteraction"])
    
    def generateMap(self):
        #generate the first node

        topLevelConceptMap={ "name": self.expertEssay.referenceEssay.essayTitle, "children": [ {"name": subtitle} for subtitle in self.expertEssay.subtitles] }
        joinedEssay="\n\n".join(self.expertEssay.expertEssayContent)

        prompt=f"""based on this essay:
{joinedEssay}
make a json for d3js colapsible tree layout.
This is the current state of the json: {json.dumps(topLevelConceptMap)}
You should break down the essay into nodes. Each nodes should represent the concept in the essay. And the nodes should have more node children. The concept should be a noun, adjective, subject, or compound.
Continue the json by filling the children nodes. Remember to further breakdown the children you add into more and more children. The node should have children and grandchildren.
make sure the JSON properties is enclosed in double quotes"""

        # print(prompt)

        client = OpenAI(
        base_url = configFile.LLMConfig["baseURL"],
        api_key = configFile.LLMConfig["APIKey"]
        )

        completion = client.chat.completions.create(
        model=configFile.LLMConfig["model"],
        messages=[{"role":"user","content":prompt}],
        temperature=0.5,
        top_p=1,
        max_tokens=2048,
        stream=True,
        frequency_penalty=0,
        presence_penalty=0
        )
        output=""
        for chunk in completion:
            if chunk.choices[0].delta.content is not None:
                output+=chunk.choices[0].delta.content
        
        print(output)

        # Find the start and end of the JSON string
        start = output.find('{')
        end = output.rfind('}') + 1

        # Extract the JSON string
        json_string = output[start:end]
        print(json_string)

        # Convert the JSON string to a Python dictionary
        mapData = json.loads(json_string)
        mapData=addIDs(mapData,prefix="e")
        mapData=giveColors(mapData)
        return mapData

    def _new_load(self):
        #query the database
        try:
            self.expertEssay._new_load()

            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select mapID,mapData from cmexpert where expertEssayID=%s",(self.expertEssay.expertEssayID,))
            current_app.config["database"].connection.commit()
            expertConceptMap=cur.fetchall()
            expertConceptMapContainer=fetchToDict(cur,expertConceptMap,outputMany=False)
            cur.close()
            expertConceptMap=expertConceptMapContainer

            #generate if not found in database
            if expertConceptMap is None:
                self.mapData=self.generateMap()
                # save to database

                cur=current_app.config["database"].connection.cursor()
                cur.execute(f"insert into cmexpert (expertEssayID,mapData) values(%s,%s);",(self.expertEssay.expertEssayID,json.dumps(self.mapData),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.mapID = cur.fetchone()[0]
                #TODO: save info to nodeInfo
                current_app.config["database"].connection.commit()
                cur.close()
                # return parsedStructure
            else:
                self.mapID=expertConceptMap["mapID"]
                self.mapData=json.loads(expertConceptMap["mapData"])
            
            return jsonify({'expertConceptMap':json.dumps(self.mapData)})
        except Exception as e:
            return errorHandler(e)

        
class nodeClass:
    def __init__(self,nodeID,mysql=None):
        current_app.config["database"]=mysql
        self.nodeID=nodeID

    def _loadInfo(self):
        #query the database
        try:
            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select nodeName,nodeInfo from cmexpertinfo where mapID=(select mapID from cmexpert where expertEssayID=(select expertEssayID from cmexpertessay where essayID=%s)) and nodeID=%s",(session["activeEssay_AIInteraction"],self.nodeID,))
            current_app.config["database"].connection.commit()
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
            
        
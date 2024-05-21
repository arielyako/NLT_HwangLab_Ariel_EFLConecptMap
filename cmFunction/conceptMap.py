from cmFunction import configFile
from flask import Response,current_app,session
import warnings
warnings.filterwarnings('ignore')
import json
from cmFunction.commonFunction import fetchToDict 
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
        self.mysql=current_app.config["database"]
        self.mapID=None
        self.essay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
        self.essay._load()
    
    def generateMap(self):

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

        # print(prompt)

        client = OpenAI(
        base_url = configFile.nvidiaConfig["baseURL"],
        api_key = configFile.nvidiaConfig["nvidiaKey"]
        )

        completion = client.chat.completions.create(
        model="meta/llama3-70b-instruct",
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
            cur=self.mysql.connection.cursor()
            cur.execute(f"select mapID,mapData from cmmain where essayID=%s",(self.essay.essayID,))
            self.mysql.connection.commit()
            conceptMap=cur.fetchall()
            conceptMapContainer=fetchToDict(cur,conceptMap,outputMany=False)
            cur.close()
            conceptMap=conceptMapContainer
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
        
        #generate if not found in database
        if conceptMap is None:
            self.mapData=self.generateMap()
             # save to database
            try:
                cur=self.mysql.connection.cursor()
                cur.execute(f"insert into cmmain (essayID,mapData) values(%s,%s);",(self.essay.essayID,json.dumps(self.mapData),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.mapID = cur.fetchone()[0]
                #TODO: save info to nodeInfo
                self.mysql.connection.commit()
                cur.close()
            # return parsedStructure
            except OperationalError as e:
                print("error: "+str(e))

        else:
            self.mapID=conceptMap["mapID"]
            try:
                self.mapData=json.loads(conceptMap["mapData"])
            except json.JSONDecodeError:
                print("Invalid JSON string")
        
        self.essay._changeStatus("mapped")
    
    def testVar(self):
        md="""{ "name": "My Favorite Chicken Satay", "children": [ { "name": "Delicious Indonesian Food", "children": [ {"name": "Traditional"}, {"name": "Indonesian"}, {"name": "Food"} ] }, { "name": "Friendly Satay Seller", "children": [ {"name": "Seller"}, {"name": "Friendly"}, {"name": "Dormitory"} ] }, { "name": "Chicken Satay Ingredients", "children": [ {"name": "Chicken"}, {"name": "Bamboo Skewer"}, {"name": "Chicken Skin"}, {"name": "Peanut Sauce"}, {"name": "Spices"}, {"name": "Sweet Soy Sauce"} ] }, { "name": "Ways to Eat Chicken Satay", "children": [ {"name": "Lontong"}, {"name": "Rice"}, {"name": "Cracker"}, {"name": "Chili Sauce"} ] }, { "name": "Recommendation", "children": [ {"name": "Must-try"}, {"name": "Indonesian Food"}, {"name": "Favorite"} ] } ] }"""
        md=json.loads(md)
        md=addIDs(json=md,prefix="s")
        md=giveColors(md)
        self.mapData=md

class expertConceptMapClass:
    def __init__(self,node=None):
        self.mapID=None
        self.mysql=current_app.config["database"]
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
        
        # self.expertEssayID=1
        #TODO:
        #query the database to get the expertEssayID from essayID
        self.expertEssay=cmExpertEssayClass(referenceEssayID=session["activeEssay_AIInteraction"])
        self.expertEssay._new_load()
        #after fixing the essay object, call essay object here instead
        self.essay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
        self.essay._load()
    
    def generateMap(self):
        #generate the first node
        topLevelConceptMap={ "name": self.essay.essayTitle, "children": [ {"name": subtitle} for subtitle in self.expertEssay.subtitles] }
        print(topLevelConceptMap)

        joinedEssay="\n\n".join(self.expertEssay.expertEssayContent)

        # prompt = f"""
        # based on this essay:{joinedEssay}
        # make a json for d3js colapsible tree layout. Each nodes should represent the concept in the essay. 
        # Continue this json by filling the children but you can't modify the existing json. The children should also have more children and nest it as deep as possible depend on the essay's content.
        # The children in the current json are the paragraph in the essay.
        # This is the current state: {json.dumps(topLevelConceptMap)}
        # output JSON only.
        # """

        # prompt=f"""based on this essay:
        # {joinedEssay}

        # make a json for d3js colapsible tree layout. Each nodes should represent the concept in the essay. The concept should be a noun, adjective, subject, or compound.
        # Continue this json by filling the children. the children you fill should have more children, grandchildren, great grandchildren or even deeper depend on the content structure.
        # Each child represent the paragraph in the essay.
        # This is the current state: {json.dumps(topLevelConceptMap)}
        # output JSON only."""

        prompt=f"""based on this essay:
        {joinedEssay}
        make a json for d3js colapsible tree layout.
        This is the current state of the json: {json.dumps(topLevelConceptMap)}
        You should break down the essay into nodes. Each nodes should represent the concept in the essay. And the nodes should have more node children. The concept should be a noun, adjective, subject, or compound.
        Continue the json by filling the children nodes. Remember to further breakdown the children you add into more and more children. The node should have children and grandchildren.
        output JSON only.
        """

        # print(prompt)

        client = OpenAI(
        base_url = configFile.nvidiaConfig["baseURL"],
        api_key = configFile.nvidiaConfig["nvidiaKey"]
        )

        completion = client.chat.completions.create(
        model="meta/llama3-70b-instruct",
        messages=[{"role":"user","content":prompt}],
        temperature=0.7,
        top_p=1,
        max_tokens=1024,
        stream=True,
        frequency_penalty=1.25,
        presence_penalty=-0.5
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

    
    # def addIDs(self,json):
    #     currentID="e"
    #     def addIDs_handler(json,currentID):
    #         json["id"]=currentID
    #         if "children" in json:
    #             curID=1
    #             for child in json["children"]:
    #                 currentID=json["id"]+"-"+str(curID)
    #                 addIDs_handler(child,currentID)
    #                 curID=curID+1
    #         return json
    #     return addIDs_handler(json,currentID)
    
    # def giveColors(self,json):
    #     colors = ["#3c91b5", "#712f80", "#61a4ad", "#d99055", "#e6194b", "#f58231", "#ffe119", "#bfef45", "#3cb44b", "#42d4f4", "#4363d8", "#911eb4", "#f032e6", "#a9a9a9"]
    #     json["color"]="#3cb55c"
    #     for idx,child in enumerate(json["children"]):
    #         child["color"]=colors[idx]
    #     return json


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
        
        #generate if not found in database
        if expertConceptMap is None:
            self.mapData=self.generateMap()
             # save to database
            try:
                cur=self.mysql.connection.cursor()
                cur.execute(f"insert into cmexpert (expertEssayID,mapData) values(%s,%s);",(self.expertEssay.expertEssayID,json.dumps(self.mapData),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.mapID = cur.fetchone()[0]
                #TODO: save info to nodeInfo
                self.mysql.connection.commit()
                cur.close()
            # return parsedStructure
            except OperationalError as e:
                print("error: "+str(e))

        else:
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
            
        
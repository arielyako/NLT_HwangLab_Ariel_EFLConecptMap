from cmFunction import configFile
from flask import Response,current_app,session,jsonify
import warnings
warnings.filterwarnings('ignore')
import json
from cmFunction.commonFunction import fetchToDict, errorHandler, remove_keys_from_dict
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
    def __init__(self,**kwargs):
        self.mapID=None

        if "essayID" in kwargs:
            essayID=kwargs["essayID"]
        elif "activeEssay_AIInteraction" in session:
            essayID=session["activeEssay_AIInteraction"]
        else:
            essayID=None

        self.essay=cmEssayClass(essayID=essayID)
        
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
        temperature=0.5,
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

        # Find the start and end of the JSON string
        start = output.find('{')
        end = output.rfind('}') + 1

        # Extract the JSON string
        json_string = output[start:end]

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
    def __init__(self,**kwargs):
        self.mapID=None
        if "essayID" in kwargs:
            self.expertEssay=cmExpertEssayClass(essayID=kwargs["essayID"])
        else:
            self.expertEssay=cmExpertEssayClass()
    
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

        # Find the start and end of the JSON string
        start = output.find('{')
        end = output.rfind('}') + 1

        # Extract the JSON string
        json_string = output[start:end]

        # Convert the JSON string to a Python dictionary
        mapData = json.loads(json_string)
        mapData=addIDs(mapData,prefix="e")
        mapData=giveColors(mapData)
        return mapData
    
    def generateNodeInfo(self):
        #extract nodes and convert it into list linearly
        def nodeListExtract(node):
            allNodeInfo=[]
            def nodeListExtractRecursor(node,depth=0):
                if depth>1:
                    nodeInfo={"id":node["id"],"name":node["name"],"suggestion":""}
                    allNodeInfo.append(nodeInfo)
                if "children" in node:
                    depth=depth+1
                    for child in node["children"]:
                        nodeListExtractRecursor(child,depth)
                    depth=depth-1

            nodeListExtractRecursor(node)
            return allNodeInfo
        
        json_format=nodeListExtract(self.mapData)
        studentEssay=self.expertEssay.referenceEssay.essayContent
        expertConceptMapInput=remove_keys_from_dict(self.mapData, ["color"])
        expertConceptMapInput=json.dumps(expertConceptMapInput)

        nodeInfoGenerationPrompt=f"""given this student's essay: {studentEssay}
please make suggestion to improve the student's essay based on each concept in this concept map written in json: {expertConceptMapInput}
concept is the node name of that json.
The suggestion may include:
1) how to explain that concept in the student's essay
2) conjunction with other concept
the output should comply with this format: {json_format}"""
        
        client = OpenAI(
            base_url = configFile.LLMConfig["baseURL"],
            api_key = configFile.LLMConfig["APIKey"]
        )
        
        response = client.chat.completions.create(
            model=configFile.LLMConfig["model"],
            messages=[
            {"role": "system", "content": "You are a professional english teacher in South East Asian teaching how to write simple essay."},
            {"role": "user", "content": nodeInfoGenerationPrompt},
            ],
            temperature=0.5,
            top_p=1,
            max_tokens=4096,
            stream=True
        )

        output=""
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                output+=chunk.choices[0].delta.content

        # print(output)
        # Find the start and end of the JSON string
        start = output.find('[')
        end = output.rfind(']') + 1
        #low level nodes data
        json_string = output[start:end]
        nodeInformation=json.loads(json_string)

        #get the section's node ID



        sections=[{"nodeID":sectionNode["id"],"name":subtitle,"suggestion":info} for subtitle,info,sectionNode in zip(self.expertEssay.subtitles,self.expertEssay.info,self.mapData["children"])]

        values=[]
        values.append((self.mapID,self.mapData["id"],self.mapData["name"],"this is your essay title"))
        for section in sections:
            values.append((self.mapID,section["nodeID"],section["name"],section["suggestion"]))
        for nodeInfo in nodeInformation:
            values.append((self.mapID,nodeInfo["id"],nodeInfo["name"],nodeInfo["suggestion"]))

        cur=current_app.config["database"].connection.cursor()
        cur.executemany(f"insert into cmexpertinfo (mapID,nodeID,nodeName,nodeInfo) values (%s,%s,%s,%s)",(values))      
        current_app.config["database"].connection.commit()
        cur.close()

    def _new_load(self):
        #query the database
        try:
            self.expertEssay._new_load()
            print(self.expertEssay.referenceEssay.essayTitle)
            

            cur=current_app.config["database"].connection.cursor()
            cur.execute(f"select mapID,mapData from cmexpert where expertEssayID=%s",(self.expertEssay.expertEssayID,))
            expertConceptMap=cur.fetchall()
            expertConceptMapContainer=fetchToDict(cur,expertConceptMap,outputMany=False)

            print(expertConceptMapContainer)
            
            expertConceptMap=expertConceptMapContainer

            #generate if not found in database
            if expertConceptMap is None:
                # generate map data and save it to the database
                self.mapData=self.generateMap()
                
                cur.execute(f"insert into cmexpert (expertEssayID,mapData) values(%s,%s);",(self.expertEssay.expertEssayID,json.dumps(self.mapData),))
                cur.execute("SELECT LAST_INSERT_ID()") #use SELECT_LAST_ID() to get the new ID
                self.mapID = cur.fetchone()[0]
                current_app.config["database"].connection.commit()

                #generate and save info to nodeInfo
                try:
                    self.generateNodeInfo()
                except:
                    pass
            else:
                self.mapID=expertConceptMap["mapID"]
                self.mapData=json.loads(expertConceptMap["mapData"])
            
            return jsonify({'expertConceptMap':json.dumps(self.mapData),'expertConceptMapID':self.mapID})
        except Exception as e:
            return errorHandler(e)
        finally:
            cur.close()

        
class nodeClass:
    def __init__(self,nodeID):
        self.nodeID=nodeID

    def _loadInfo(self,username,expertMapID):
        try:
            cur=current_app.config["database"].connection.cursor()
            #TODO: record the node click
            
            #get the node info
            cur.execute(f"select nodeInfo from cmexpertinfo where mapID=%s and nodeID=%s",(expertMapID,self.nodeID,))
            nodeInfo=cur.fetchone()

            if nodeInfo:
                nodeInfo=nodeInfo[0]
            else:
                #check if only 1 missing or missing all
                cur.execute(f"select count(nodeID) from cmexpertinfo where mapID=%s",(expertMapID,))
                nodeCount=cur.fetchone()[0]
                if nodeCount==0:
                    #TODO: send a response to front end to send another response to backend to generate node info again
                    return jsonify({"missingAll":True})
                else:
                    nodeInfo="node suggestion missing"

            if username is not None:
                cur.execute(f"insert into nodeclickhistory (username,expertMapID,nodeID) values(%s,%s,%s)",(username,expertMapID,self.nodeID,))
                current_app.config["database"].connection.commit()
                
            return jsonify({"nodeInfo":nodeInfo})
        
        except OperationalError as e:
            print("error: "+str(e))
            print(e)
        finally:
            cur.close()
            
        
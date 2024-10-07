from cmFunction import configFile
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response, current_app
from cmFunction.commonFunction import errorHandler,fetchToDict, constructScore
from cmFunction import configFile
import jsons,json

import time

class abilityTestClass:
    def __init__(self):
        self.essayContent=None
        self.photos={}
        self.instruction=None
        self.studentTestTableName=None
        self.timeLimit=None
        self.doneField=None

        self.idField:str=None
        self.ID:int=None
        self.essayContent:str=None
        self.dateSubmitted=None

        self.score:float=None
        

    def _getWritingPrompt(self,username):
        try:
            self._getWritingPrompt_content(username)
            return jsonify({"photos":self.photos,"instruction":self.instruction,"timeLimit":self.timeLimit})
        except Exception as e:
            return errorHandler(e)

    def _submitEssay(self,essayContent):
        try:
            cur=current_app.config["database"].connection.cursor()
            #save it to the database
            cur.execute(f"insert into {self.studentTestTableName} (username,essayContent) values (%s,%s)",(session["username"],essayContent,))
            #change the test done status
            cur.execute(f"update cmuser set {self.doneField}=%s where username=%s",(True,session["username"]))
            current_app.config["database"].connection.commit()
            cur.close()

            session[self.doneField]=True

            return Response(status=204)
        except Exception as e:
            return errorHandler(e)
    
    def getAbilityTestStatus(self):
        abilityTestStatus={}
        for abilityTest in ["pre","post"]:
            abilityTestStatus[abilityTest+"TestDone"]={"text":"done","class":"text-primary"} if session[abilityTest+"TestDone"] else {"text":"not done","class":"text-secondary"}
            abilityTestStatus[abilityTest+"TestOpen"]={"text":"open","class":"text-primary"} if current_app.config[abilityTest+"TestOpen"] else {"text":"closed","class":"text-secondary"}
            if not session[abilityTest+"TestDone"] and current_app.config[abilityTest+"TestOpen"]:
                abilityTestStatus[abilityTest+"TestLinkState"]=None
            else:
                abilityTestStatus[abilityTest+"TestLinkState"]="disabled"

        abilityTestStatus["preTestPhoto"]="preTest3.webp"
        abilityTestStatus["postTestPhoto"]="preTest2.webp"
        return abilityTestStatus
    
    def _checkStudentStatus(self,userGroupFilter):
        #setup base query
        baseQuery = f"select username, realName, {self.doneField} from cmuser"
        queryParams = []

        print(userGroupFilter,type(userGroupFilter))
        #add filter to the query
        if userGroupFilter is not None and userGroupFilter!="":
            userGroupFilter=json.loads(userGroupFilter)

            if len(userGroupFilter)==0:
                return jsonify({"studentStatus":[]})
            
            userGroupFilter=tuple(userGroupFilter)
            baseQuery=baseQuery+f" where userGroup in %s"
            queryParams.append(userGroupFilter)

        
        cur=current_app.config['database'].connection.cursor()
        

        cur.execute(baseQuery,queryParams)
        studentStatus=cur.fetchall()
        studentStatus=fetchToDict(cur,studentStatus,outputMany=True)
        cur.close()

        return jsonify({"studentStatus":studentStatus})
    
    def _reset(self,username):
        cur=current_app.config['database'].connection.cursor()
        

        cur.execute(f"update cmUser set {self.doneField}=0 where username=%s",(username,))
        cur.execute(f"delete from {self.studentTestTableName} where username=%s",(username,))
        studentStatus=cur.fetchall()
        studentStatus=fetchToDict(cur,studentStatus,outputMany=True)
        current_app.config['database'].connection.commit()
        cur.close()

        return Response(status=204)
    
    def _teacherBrowse(self,teacherID,gradedFilter):
        cur=current_app.config['database'].connection.cursor()

        if gradedFilter is not None and gradedFilter!="":
            gradedFilter=json.loads(gradedFilter)

            if len(gradedFilter)==0:
                return jsonify([])
            
            gradedFilter=tuple(gradedFilter)
        else:
            gradedFilter=(True,False)

        
        # pageSize=20
        # offset=(pageNumber - 1) * pageSize

        # def baseQuery(cols,paginationSetup=None):
        #     baseQuery=f"with stat as (SELECT {self.studentTestTableName}.*, CASE WHEN {self.studentTestTableName}_score.{self.idField} IS NOT NULL THEN TRUE ELSE FALSE END AS graded FROM {self.studentTestTableName} LEFT JOIN {self.studentTestTableName}_score ON {self.studentTestTableName}.{self.idField} = {self.studentTestTableName}_score.{self.idField}) select {cols} from stat where graded in %s {paginationSetup}"
        #     return baseQuery
        
        # countQuery=baseQuery("count(*) as numRow")
        # selectQuery=baseQuery("*",f"limit %s offset %s")

        # cur.execute(countQuery,(gradedFilter,))
        # totalRows = cur.fetchone()[0]

        # total_pages=(totalRows+pageSize-1)//pageSize

        cur.execute(f"with stat as (SELECT {self.studentTestTableName}.{self.idField}, SUBSTRING({self.studentTestTableName}.essayContent,1,50) as essayContent,scoreTable.coherenceCohesion,scoreTable.lexicalResource,scoreTable.grammar,scoreTable.overall, CASE WHEN scoreTable.{self.idField} IS NOT NULL THEN TRUE ELSE FALSE END AS graded FROM {self.studentTestTableName} LEFT JOIN (SELECT * FROM {self.studentTestTableName}_score WHERE raterUsername=%s) AS scoreTable ON {self.studentTestTableName}.{self.idField} = scoreTable.{self.idField}) select * from stat where graded in %s",(teacherID,gradedFilter,))
        testTable=cur.fetchall()
        testTable=fetchToDict(cur,testTable,outputMany=True)
        cur.close()

        return jsonify(testTable)

    
    def _load(self,raterUsername=None):
        try:
            if raterUsername is None:
                raterUsername=session['username']
        except:
            pass

        cur=current_app.config['database'].connection.cursor()
        #SELECT testTable.*,scoreTable.* FROM cmpretest as testTable LEFT JOIN (SELECT * FROM cmpretest_score WHERE raterUsername='teacher01') AS scoreTable ON testTable.pretestID=scoreTable.pretestID WHERE testTable.pretestID=15;


        cur.execute(f"SELECT testTable.{self.idField},testTable.essayContent,testTable.dateSubmitted, scoreTable.taskAchievement,scoreTable.coherenceCohesion,scoreTable.lexicalResource,scoreTable.grammar,scoreTable.overall FROM {self.studentTestTableName} as testTable LEFT JOIN (SELECT * FROM {self.studentTestTableName}_score WHERE raterUsername=%s) AS scoreTable ON testTable.{self.idField}=scoreTable.{self.idField} WHERE testTable.{self.idField}=%s;",(raterUsername,self.ID,))
        testContent=cur.fetchall()
        testContent=fetchToDict(cur,testContent,outputMany=False)
        cur.close()

        self.essayContent=testContent["essayContent"]
        self.dateSubmitted=testContent["dateSubmitted"]
        self.scores=constructScore(testContent)

        return jsonify(jsons.dump(self))
    
    def _submitScore(self,scores,raterUsername=None):
        try:
            if raterUsername is None:
                raterUsername=session['username']
            scores=json.loads(scores)
        except:
            pass
        
        #calculate the overall score
        scores['overall']=float(sum([int(val) for val in list(scores.values())])) / len(scores)
        #construct the query
        scoringRubric=configFile.experimentalConfig["scoringRubric"]["fullName"]
        scoringRubric_forQuery=', '.join(scoringRubric)
        scoringRubric_forQueryValue=', '.join([f"%s" for i in range(len(scoringRubric))])
        update_clause = ', '.join([f"{col} = VALUES({col})" for col in scoringRubric])
        query = f"""
            INSERT INTO {self.studentTestTableName}_score ({self.idField}, raterUsername, {scoringRubric_forQuery})
            VALUES (%s, %s, {scoringRubric_forQueryValue})
            ON DUPLICATE KEY UPDATE
            {update_clause}
        """

        value = (self.ID, raterUsername) + tuple(scores[key] for key in scores)
        cur=current_app.config['database'].connection.cursor()
        
        cur.execute(query,value)

        current_app.config['database'].connection.commit()
        cur.close()

        return jsonify(scores)




class preTestClass(abilityTestClass):
    def __init__(self,**kwargs):
        super().__init__()
        self.studentTestTableName="cmpretest"
        self.doneField="preTestDone"
        self.idField="pretestID"

        if "preTestID" in kwargs:
            self.ID=kwargs["preTestID"]

    def _checkOpenStatus(self):
        abilityTestStatus={}

        abilityTestStatus["preTestDone"]={"text":"done","class":"text-primary"} if session["preTestDone"] else {"text":"not done","class":"text-secondary"}
        abilityTestStatus["preTestOpen"]={"text":"open","class":"text-primary"} if current_app.config["preTestOpen"] else {"text":"closed","class":"text-secondary"}

        if not session["preTestDone"] and current_app.config["preTestOpen"]:
            abilityTestStatus["preTestLinkState"]=None
        else:
            abilityTestStatus["preTestLinkState"]="disabled"
        
        abilityTestStatus["preTestPhoto"]="preTest3.webp"
        

        return abilityTestStatus

    def _getWritingPrompt_content(self,username):
        self.photos={1:{"photoDirectory":"preTest1.jpg","photoDescription_byModel":"coffee farmers are harvesting coffee cherries"},2:{"photoDirectory":"preTest2.webp","photoDescription_byModel":"coffee beans are being milled"},3:{"photoDirectory":"preTest3.webp","photoDescription_byModel":"coffee being served to the customers"}}
        self.instruction="The photos above showed the major steps of coffee from seed to cup. Describe the process in at least 150 words."
        self.timeLimit=configFile.experimentalConfig["preTestTimeLimit"]

class postTestClass(abilityTestClass):
    def __init__(self,**kwargs):
        super().__init__()
        self.studentTestTableName="cmposttest"
        self.timeLimit=None
        self.doneField="postTestDone"
        self.idField="posttestID"

        if "postTestID" in kwargs:
            self.ID=kwargs["postTestID"]

    def _getWritingPrompt_content(self,username):
        query=f"""
            SELECT * FROM `posttesttopic` WHERE testTopicID=(
                select postTestTopic from cmusergroup where userGroup=(
                    select userGroup from cmuser where username=%s
                )
            );
        """

        cur=current_app.config['database'].connection.cursor()
        cur.execute(query,(username,))
        postTestTopic=cur.fetchall()
        postTestTopic=fetchToDict(cur,postTestTopic,outputMany=False)

        self.photos={n:{"photoDirectory":postTestTopic["photo"+str(n)],"photoDescription_byModel":postTestTopic["photo"+str(n)+"Caption"]} for n in [1,2,3]}

        self.instruction=postTestTopic["instruction"]

    


        # self.photos={1:{"photoDirectory":"/cmphotos/postTest1","photoDescription_byModel":"coffee farmers are harvesting coffee cherries"},2:{"photoDirectory":"/cmphotos/postTest2","photoDescription_byModel":"coffee beans are being milled"},3:{"photoDirectory":"/cmphotos/postTest3","photoDescription_byModel":"coffee being served to the customers"}}
        # self.instruction="The photos above showed the major steps of coffee from seed to cup. Describe the process in at least 150 words."
        self.timeLimit=configFile.experimentalConfig["postTestTimeLimit"]
    
    def _open(self,userGroup,openPostTest):
        cur=current_app.config['database'].connection.cursor()
        cur.execute(f"update cmusergroup set postTestOpen=%s where userGroup=%s",(openPostTest,userGroup,))
        current_app.config['database'].connection.commit()

        return Response(status=204)
    
    def _getOpenStatus(self):
        cur=current_app.config['database'].connection.cursor()
        cur.execute(f"select * from cmusergroup")
        pass
    
    def _checkOpenStatus(self,userGroup,username,userType):
        #check if the group is open
        cur=current_app.config['database'].connection.cursor()
        cur.execute(f"select postTestOpen from cmusergroup where userGroup=(select userGroup from cmuser where username=%s)",(username,))
        userGroupOpen=cur.fetchone()[0]

        if userType=="CG1":
            suffx="_cg1"
        else:
            suffx=""

        #check if the student is egligible
        topics=configFile.experimentalConfig["topics"]
        
        topicQueries=[f"COALESCE(SUM(CASE WHEN essayTopic = {topic} THEN 1 ELSE 0 END), 0) as topic{topic}" for topic in topics]
        topicQueriesMerged=", ".join(topicQueries)

        query=f"""
           SELECT 
                {topicQueriesMerged}
            FROM 
                cmessayrevision{suffx}
            LEFT JOIN 
                (SELECT essayID, essayTopic FROM cmessay) as cmessay
            ON 
                cmessay.essayID = cmessayrevision{suffx}.draftEssayID
            WHERE 
                essayStatus = 'revision_finalized'
                AND username = %s;
            """
        
        cur.execute(query,(username,))
        userTopicProgress=cur.fetchall()
        userTopicProgress=fetchToDict(cur,userTopicProgress,outputMany=False)

        userTopicDone=[True if count>0 else False for count in userTopicProgress.values()]

        allTopicFinished=all(userTopicDone)
        self.postTestOpen=all([userGroupOpen,allTopicFinished])

        abilityTestStatus={}
        abilityTestStatus["postTestDone"]={"text":"done","class":"text-primary"} if session["postTestDone"] else {"text":"not done","class":"text-secondary"}
        abilityTestStatus["postTestOpen"]={"text":"open","class":"text-primary"} if self.postTestOpen else {"text":"closed","class":"text-secondary"}

        if not session["postTestDone"] and self.postTestOpen:
            abilityTestStatus["postTestLinkState"]=None
        else:
            abilityTestStatus["postTestLinkState"]="disabled"

        abilityTestStatus["postTestPhoto"]="postTest3.jpg"

        return abilityTestStatus
    
        # abilityTestStatus={}

        # abilityTestStatus["postTestDone"]={"text":"done","class":"text-primary"} if session["postTestDone"] else {"text":"not done","class":"text-secondary"}
        # abilityTestStatus["postTestOpen"]={"text":"open","class":"text-primary"} if current_app.config["postTestOpen"] else {"text":"closed","class":"text-secondary"}

        # if not session["postTestDone"] and current_app.config["postTestOpen"]:
        #     abilityTestStatus["postTestLinkState"]=None
        # else:
        #     abilityTestStatus["postTestLinkState"]="disabled"
        
        # abilityTestStatus["postTestPhoto"]="postTest3.webp"
        

        # return abilityTestStatus
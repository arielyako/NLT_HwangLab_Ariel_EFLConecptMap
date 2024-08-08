from cmFunction import configFile
from flask import Flask, render_template, request, session, redirect, url_for,jsonify, Response, current_app
from cmFunction.commonFunction import errorHandler
from cmFunction import configFile
import jsons

class abilityTestClass:
    def __init__(self):
        self.essayContent=None
        self.photos={}
        self.instruction=None
        self.studentTestTableName=None
        self.timeLimit=None
        self.doneField=None

    def _getWritingPrompt(self):
        try:
            self._getWritingPrompt_content()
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


class preTestClass(abilityTestClass):
    def __init__(self):
        super().__init__()
        self.studentTestTableName="cmpretest"
        self.doneField="preTestDone"

    def _getWritingPrompt_content(self):
        self.photos={1:{"photoDirectory":"preTest1.jpg","photoDescription_byModel":"coffee farmers are harvesting coffee cherries"},2:{"photoDirectory":"preTest2.webp","photoDescription_byModel":"coffee beans are being milled"},3:{"photoDirectory":"preTest3.webp","photoDescription_byModel":"coffee being served to the customers"}}
        self.instruction="The photos above showed the major steps of coffee from seed to cup. Describe the process in at least 150 words."
        self.timeLimit=configFile.experimentalConfig["preTestTimeLimit"]

class postTestClass(abilityTestClass):
    def __init__(self):
        super().__init__()
        self.studentTestTableName="cmposttest"
        self.timeLimit=None
        self.doneField="postTestDone"

    def _getWritingPrompt_content(self):
        self.photos={1:{"photoDirectory":"/cmphotos/preTest1","photoDescription_byModel":"coffee farmers are harvesting coffee cherries"},2:{"photoDirectory":"/cmphotos/preTest2","photoDescription_byModel":"coffee beans are being milled"},3:{"photoDirectory":"/cmphotos/preTest3","photoDescription_byModel":"coffee being served to the customers"}}
        self.instruction="The photos above showed the major steps of coffee from seed to cup. Describe the process in at least 150 words."
        self.timeLimit=configFile.experimentalConfig["postTestTimeLimit"]
from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort, Blueprint, current_app
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException
from cmFunction.userSessions import teacherAdminClass

from cmFunction.essay import cmEssayClass
from cmFunction.album_photo import cmAlbumClass,cmPhotoClass
from cmFunction.expertEssay import cmExpertEssayClass
from cmFunction.conceptMap import nodeClass, expertConceptMapClass, conceptMapClass
from cmFunction.note import noteClass
from cmFunction.essayRevision import cmEssayRevisionClass_EG,cmEssayRevisionClass_CG1
from cmFunction.abilityTest import abilityTestClass,postTestClass, preTestClass
from adminScripts.commonAdminFunction import getWritingStatus
from cmFunction.commonFunction import fetchToDict
import os
import sys
import json

# Get the current script's directory
current_directory = os.path.dirname(os.path.realpath(__file__))

# Get the parent directory
parent_directory = os.path.dirname(current_directory)

# Add the parent directory to sys.path
sys.path.insert(0, parent_directory)

from cmFunction import configFile

teacherApp = Blueprint('teacherApp', __name__,template_folder="templates",static_folder="static")

    

def getIPWhitelist():
    IPWhitelist=["127.0.0.1"]
    return IPWhitelist

@teacherApp.before_request
def checkAuth():
    if ("userType" not in session or session["userType"] not in ["teacher","superAdmin"]) and ("logged_in" in session and "userType" in session):
        abort(403)

# @teacherApp.before_request
# def checkIP():
#     if request.remote_addr not in getIPWhitelist():
#         abort(403)


@teacherApp.before_request
def checkLogin():
    if "teacher_logged_in" not in session and session.get("teacher_logged_in")!=False and request.endpoint!="teacherApp.login" and request.endpoint!="teacherApp.loginSubmit":
        return redirect(url_for("teacherApp.login"))

@teacherApp.route("/")
def home():
    return render_template("teacherDashboard.html")

@teacherApp.route("/login")
def login():
    #securing
    superSecretKey="JKcido20dsdifjMXsdldo2fkfk(djfkllSD)ikdkfmCVj66ds78890--SDjdh2CSf3jjlasuoawui102h0ng2jg98n28nu8sdunc98un27y127y7yf78y389un89usduiji78hweihsduijuijfsduuihwef2389u89uerf89un2389un8unasduojnuojnfd89usdc189u1289u1289uunfvuojnwe89unojn"
    if request.args.get("a80fvuvf80u-JCueudj")==superSecretKey:
        return render_template("teacherLogin.html")
    else:
        abort(403)

@teacherApp.route("/login/submit",methods=["POST"])
def loginSubmit():
    userKey=request.form.get("userKey")
    teacherAdmin=teacherAdminClass()
    return teacherAdmin._login(userKey)

@teacherApp.route("/logout",methods=["GET"])
def logout():
    teacherAdmin=teacherAdminClass()
    teacherAdmin._logout()
    return redirect("/teacher/login?a80fvuvf80u-JCueudj=JKcido20dsdifjMXsdldo2fkfk(djfkllSD)ikdkfmCVj66ds78890--SDjdh2CSf3jjlasuoawui102h0ng2jg98n28nu8sdunc98un27y127y7yf78y389un89usduiji78hweihsduijuijfsduuihwef2389u89uerf89un2389un8unasduojnuojnfd89usdc189u1289u1289uunfvuojnwe89unojn")


#student data
@teacherApp.route("/studentData/userkeys",methods=["GET"])
def renderUserKeyPage():
    return render_template("participantData.html")

@teacherApp.route("/studentData/userkeys/getData",methods=["GET"])
def getStudentUserKey():
    cur=current_app.config["database"].connection.cursor()
    cur.execute(f"select username,realName,userGroup,userKey from cmuser")
    allUser=cur.fetchall()
    allUser=fetchToDict(cur,allUser,outputMany=True)

    return jsonify(allUser)

#pre-tests

#status
@teacherApp.route("/pre-test/checkStatus",methods=["GET"])
def renderPretestPage():
    return render_template("teacherTool.html",filters=["userGroup"],scripts="preTestStatus")

@teacherApp.route("/pre-test/checkStatus/getStatus",methods=["POST"])
def preTestCheckStatus():
    preTest=preTestClass()
    userGroupFilter=request.form.get("userGroupFilter")
    return preTest._checkStudentStatus(userGroupFilter)

@teacherApp.route("/pre-test/checkStatus/reset",methods=["POST"])
def resetpreTest():
    resetUsername=request.form.get("username")
    preTest=preTestClass()
    return preTest._reset(resetUsername)

#scoring
@teacherApp.route("/getScoringRubric",methods=["GET"])
def sendScoringRubric():
    rubricType=request.args.get("rubricType")
    scoringRubric=configFile.experimentalConfig["scoringRubric"][rubricType]
    return jsonify(scoringRubric)

@teacherApp.route("/pre-test/browse",methods=["GET"])
def renderPretestBrowsePage():
    return render_template("teacherTool.html",filters=["isGraded"],scripts="preTestBrowse")

@teacherApp.route("/pre-test/browse/getData",methods=["POST"])
def preTestBrowse():
    preTest=preTestClass()
    gradedFilter=request.form.get("gradedFilter")
    return preTest._teacherBrowse(session["username"],gradedFilter)

@teacherApp.route("/pre-test/load",methods=["POST"])
def loadPreTest():
    preTestID=request.form.get("testID")
    preTest=preTestClass(preTestID=preTestID)
    return preTest._load()

@teacherApp.route("/pre-test/submitScore",methods=["POST"])
def scorePreTest():
    preTestID=request.form.get("activeID")
    preTest=preTestClass(preTestID=preTestID)
    scores=request.form.get("scores")
    print(scores)
    return preTest._submitScore(scores)

@teacherApp.route("/post-test/browse",methods=["GET"])
def renderposttestBrowsePage():
    return render_template("teacherTool.html",filters=["isGraded"],scripts="postTestBrowse")

@teacherApp.route("/post-test/browse/getData",methods=["POST"])
def postTestBrowse():
    postTest=postTestClass()
    gradedFilter=request.form.get("gradedFilter")
    return postTest._teacherBrowse(session["username"],gradedFilter)

@teacherApp.route("/post-test/load",methods=["POST"])
def loadpostTest():
    postTestID=request.form.get("testID")
    postTest=postTestClass(postTestID=postTestID)
    return postTest._load()

@teacherApp.route("/post-test/submitScore",methods=["POST"])
def scorepostTest():
    postTestID=request.form.get("activeID")
    postTest=postTestClass(postTestID=postTestID)
    scores=request.form.get("scores")
    print(scores)
    return postTest._submitScore(scores)

#album

#monitoring
@teacherApp.route("/album/checkStatus",methods=["GET"])
def renderAlbumCheckPage():
    return render_template("teacherTool.html",filters=["userGroup"],scripts="albumStatus")

@teacherApp.route("/album/checkStatus/getData",methods=["POST"])
def albumCheck():
    userGroupFilter=request.form.get("userGroupFilter")
    album=cmAlbumClass()
    return album._teacherBrowse(userGroupFilter)



#writing activities

@teacherApp.route("/writing/checkStatus",methods=["GET"])
def renderWritingCheckPage():
    return render_template("teacherTool.html",filters=["userGroup"],scripts="writingStatus")

@teacherApp.route("/writing/checkStatus/getData",methods=["POST"])
def writingCheck():
    userGroupFilter=request.form.get("userGroupFilter")
    essayTopic=request.args.get("topic")

    print(userGroupFilter)
    print(essayTopic)

    studentWritingStatus=getWritingStatus(userGroupFilter,essayTopic)
        
    return studentWritingStatus

@teacherApp.route("/finalWritingEG/browse",methods=["GET"])
def renderBrowseEG():
    return render_template("teacherRevisionBrowse.html")

@teacherApp.route("/finalWritingCG/browse",methods=["GET"])
def renderBrowseCG():
    return render_template("teacherRevisionBrowse.html")

@teacherApp.route("/finalWritingEG/browse/getData",methods=["GET"])
def browseEG():
    try:
        cmEssayRevision=cmEssayRevisionClass_EG()
    except:
        return jsonify({"items":[],"allowAddNew":False})

    return cmEssayRevision._peerBrowse(topRecommendation=False)

@teacherApp.route("/finalWritingCG/browse/getData",methods=["GET"])
def browseCG():
    try:
        cmEssayRevision=cmEssayRevisionClass_CG1()
    except:
        return jsonify({"items":[],"allowAddNew":False})

    return cmEssayRevision._peerBrowse(topRecommendation=False)

@teacherApp.route("/finalWritingEG/<essayRevisionID>",methods=["GET"])
def teacherEssayRevisionEG(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass_EG(essayRevisionID=essayRevisionID)
    return render_template("writingCycle.html",ID=essayRevisionID,userType="EG")

@teacherApp.route("/finalWritingEG/<essayRevisionID>/load/getData",methods=["GET"])
def teacherEssayRevisionEGLoad(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass_EG(essayRevisionID=essayRevisionID)
    
    return cmEssayRevision._load(allowWrite=False)

@teacherApp.route("/finalWritingEG/<essayRevisionID>/loadConceptMap",methods=["GET"])
def teacherEssayRevisionLoadCM(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass_EG(essayRevisionID=essayRevisionID)
    cmEssayRevision._load(allowWrite=False)
    draftEssayID=cmEssayRevision.draftEssay.essayID
    conceptMap=conceptMapClass(essayID=draftEssayID)
    return conceptMap._new_load()

@teacherApp.route("/finalWritingEG/<essayRevisionID>/loadExpertConceptMap",methods=["GET"])
def teacherEssayRevisionLoadECM(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass_EG(essayRevisionID=essayRevisionID)
    cmEssayRevision._load(allowWrite=False)
    draftEssayID=cmEssayRevision.draftEssay.essayID
    expertConceptMap=expertConceptMapClass(essayID=draftEssayID)
    return expertConceptMap._new_load()

@teacherApp.route("/finalWritingEG/<essayRevisionID>/getMapInfo",methods=["POST"])
def getMapInfo(essayRevisionID):
    selectedID=request.form.get('nodeID')
    selectedMapID=request.form.get('mapID')
    node=nodeClass(selectedID)
    return node._loadInfo(None,selectedMapID)

@teacherApp.route("/finalWritingCG/<essayRevisionID>",methods=["GET"])
def teacherEssayRevisionCG(essayRevisionID):
    return render_template("writingCycle.html",ID=essayRevisionID,userType="CG")

@teacherApp.route("/finalWritingCG/<essayRevisionID>/load/getData",methods=["GET"])
def teacherEssayRevisionCGLoad(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass_CG1(essayRevisionID=essayRevisionID)
    return cmEssayRevision._load(allowWrite=False)

#concept map reset

#post-test
@teacherApp.route("/post-test/open",methods=["GET"])
def renderPosttestOpenerPage():
    userGroups={1:"12A",2:"12B",3:"12C",4:"12D",5:"12E",6:"12F",7:"12G"}
    return render_template("postTestOpener.html",userGroups=userGroups)

@teacherApp.route("/post-test/open/getOpenStatus",methods=["GET"])
def postTestGetOpenStatus():
    postTest=postTestClass()
    return postTest._getOpenStatus()

@teacherApp.route("/post-test/open/openAGroup",methods=["PUT"])
def PosttestOpen():
    response=request.get_json()
    userGroup=response["userGroup"]
    openPostTest=response["openPostTest"]

    print(userGroup,type(openPostTest))

    postTest=postTestClass()
    return postTest._open(userGroup,openPostTest)

@teacherApp.route("/post-test/checkStatus",methods=["GET"])
def renderposttestPage():
    return render_template("teacherTool.html",filters=["userGroup"],scripts="postTestStatus")

@teacherApp.route("/post-test/checkStatus/getStatus",methods=["POST"])
def postTestCheckStatus():
    postTest=postTestClass()
    userGroupFilter=request.form.get("userGroupFilter")
    return postTest._checkStudentStatus(userGroupFilter)

@teacherApp.route("/post-test/checkStatus/reset",methods=["POST"])
def resetpostTest():
    resetUsername=request.form.get("username")
    postTest=postTestClass()
    return postTest._reset(resetUsername)


@teacherApp.route("/scoreRecap",methods=["GET"])
def scoreRecapPage():
    return render_template("scoreRecap.html")
    


from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort, Blueprint, current_app
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException

import time
from flask import g
from cmFunction.commonFunction import showDIV,errorHandler,activityLogging
import os
import json
import jsons


from cmFunction import configFile

from cmFunction.userSessions import cmUserClass
from cmFunction.essay import cmEssayClass
from cmFunction.album_photo import cmAlbumClass,cmPhotoClass
from cmFunction.expertEssay import cmExpertEssayClass
from cmFunction.conceptMap import nodeClass, expertConceptMapClass, conceptMapClass
from cmFunction.note import noteClass
from cmFunction.essayRevision import cmEssayRevisionClass_EG,cmEssayRevisionClass_CG1
from cmFunction.abilityTest import abilityTestClass,postTestClass, preTestClass

studentApp=Blueprint("studentApp",__name__)

cmEssayRevisionClass={"EG":cmEssayRevisionClass_EG,'CG1':cmEssayRevisionClass_CG1,'unassigned':None}
#utilities


# @app.before_request
# def make_session_permanent():
#     session.permanent = False

@studentApp.before_request
def checkLogin():
    if "logged_in" not in session or session['logged_in']==False:
        if not request.path.startswith('/static') and not request.path.startswith("/login"):
            return redirect('/login')

@studentApp.before_request
def checkUserTypePermission():
    for learningActivity in current_app.config["learningActivities"]:
        if request.path==learningActivity["url"]:
            if "userType" in session and session["userType"] not in learningActivity["participants"]:
                abort(403)

@studentApp.before_request
def checkPreTestStat():
    if "preTestDone" in session and session["preTestDone"]==False and request.path not in ["/","/logout"] and not request.path.startswith('/static') and not request.path.startswith("/pre-test") and not request.path.startswith("/cmphotos") and not request.path.startswith("/help") and not request.path.startswith("/about"):  
        if request.path.startswith("/friendEssay"):
            return Response(status=403)
        return redirect("/pre-test")

# @studentApp.before_request
# def checkPostTestStat():
#     if "postTestDone" in session and session["postTestDone"] and request.path not in ["/","/logout"] and not request.path.startswith('/static') and not request.path.startswith("/cmphotos") and not request.path.startswith("/help") and not request.path.startswith("/about"):
#         if request.path.startswith("/friendEssay"):
#             return Response(status=403)
#         return abort(403)

@studentApp.before_request
def activityLogging_():
    if not request.path.startswith('/static') and not request.path.startswith('/cmphotos') and not current_app.debug:
        ip = request.remote_addr
        username = session.get("username", "Not logged in")
        formData = request.form.to_dict() if request.form else "No form data"

        logDetail={"ip":ip,"username":username,"requestPath":request.path,"requestMethod":request.method,"formData":formData}
        activityLogging(logDetail)




#user and home
@studentApp.route('/')
def home():
    # abilityTest=abilityTestClass()
    # abilityTestStatus=abilityTest.getAbilityTestStatus()
    try:
        preTest=preTestClass()
        preTestStatus=preTest._checkOpenStatus()
        postTest=postTestClass()
        postTestStatus=postTest._checkOpenStatus(userGroup=session["userGroup"],username=session["username"],userType=session["userType"])

        abilityTestStatus=preTestStatus|postTestStatus

        return render_template("dashboard.html",abilityTestStatus=abilityTestStatus)
    except:
        cmUser=cmUserClass()
        cmUser._logout()
        return redirect("/login")

    
@studentApp.route("/login",methods=["GET"])
def login():
    return render_template("login.html")

@studentApp.route("/login/submit",methods=["POST"])
def loginSubmit():
    userKey=request.form.get("userKey")
    cmUser=cmUserClass()
    return cmUser._login(userKey)

@studentApp.route("/logout")
def logout():
    cmUser=cmUserClass()
    cmUser._logout()
    return redirect("/login")


#album activity

@studentApp.route("/albumCompose/new",methods=["GET"])
def newAlbum():
    cmAlbum=cmAlbumClass()
    cmAlbum._initializeModel()
    return cmAlbum._new()

@studentApp.route("/myalbum/loadRawAlbum",methods=["GET","POST"])
def loadRawAlbum():
    if request.form.get("albumID"):
        albumID=request.form.get("albumID")
        if albumID is not None:
            cmAlbum=cmAlbumClass(albumID=albumID)
    else:
        cmAlbum=cmAlbumClass()
    return cmAlbum._load()

@studentApp.route('/albumCompose/load',methods=["POST","GET"])
def albumComposeLoad2():
    try:
        cmAlbum=cmAlbumClass()
        cmAlbum._initializeModel()
        time.sleep(0.75)
        session["activeAlbumID"]=request.form.get("albumID")
        return "/albumCompose"
    except Exception as e:
        return errorHandler(e)

@studentApp.route('/albumCompose/browse',methods=["GET","POST"])
def albumComposeBrowse2():
    return render_template("essayRevisionBrowser.html")

@studentApp.route('/albumCompose/browse/getData',methods=["GET"])
def albumComposeBrowse2GetData():
    cmAlbum=cmAlbumClass()
    #albumList=cmAlbum._browse(("working","good"))
    #return jsonify({"items":albumList,"allowAddNew":True,"restrictions":None,"cardType":"album","filters":["albumName"]})
    return cmAlbum._browse(("working","good"))

@studentApp.route('/albumCompose',methods=["GET","POST"])
def albumCompose():
    if "activeAlbumID" in session:
        return render_template('albumCompose.html')
    else:
        return redirect(url_for("browseAlbum"))

@studentApp.route('/albumCompose/uploadPhoto',methods=["GET","POST"])
def uploadPhoto():
    cmAlbum=cmAlbumClass()
    if request.method=="POST":
        if 'photoFile' not in request.files:
            return redirect(request.url)
        photoFile= request.files['photoFile']

        return cmAlbum._uploadPhoto(photoFile)

@studentApp.route('/albumCompose/saveEditDescription',methods=["GET","POST"])
def saveEditDescription():
    
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        # return cmAlbum.photos[targetedPhotoID]._saveEditDescription(request.form.get('photoDescription_byStudent'))
        return cmphoto._saveEditDescription(request.form.get('photoDescription_byStudent'))

@studentApp.route('/albumCompose/setCover',methods=["GET","POST"])
def setCover():
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        return cmphoto._setCover()

@studentApp.route('/albumCompose/updateAlbumName',methods=["GET","POST"])
def updateAlbumName():
    cmAlbum=cmAlbumClass()
    if request.method=="POST":
        return cmAlbum._updateAlbumName(request.form.get('albumName'))

@studentApp.route('/albumCompose/deletePhoto',methods=["DELETE"])
def deletePhoto():
    if request.method=="DELETE":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        return cmphoto._deletePhoto()

@studentApp.route('/myalbums/browseGood',methods=["GET","POST"])
def browseAlbum2():
    cmAlbum=cmAlbumClass()
    return cmAlbum._browse(("good",),itemOnly=True)


#writing activity 1

@studentApp.route('/writingActivity1')
def writingActivity1():
    # cmEssay=cmEssayClass()
    # cmAlbum=cmAlbumClass()
    # cmEssay._load()  
    #return render_template('writingActivity1.html',essayTitle=cmEssay.essayTitle,essayContent=cmEssay.essayContent,albumList=cmAlbum._browse(("good",)), album=cmEssay.album)
    return render_template('writingActivity1.html')

@studentApp.route('/writingActivity1/save',methods=["GET","POST"])
def essaySave():
    if request.method=="POST":
        activeEssay=request.form.get('essayID')
        cmEssay=cmEssayClass(essayID=activeEssay) 
        return cmEssay._save(request.form.get('essayTitle'),request.form.get('essayContent'))

@studentApp.route('/writingActivity1/browse/getData',methods=["GET"])
def EssayDraftBrowser():
    cmEssay=cmEssayClass()
    # essayList=cmEssay._browse(("working","finalized","mapped"))
    # return jsonify({"items":essayList,"allowAddNew":True,"restrictions":["mapped"]})
    return cmEssay._browse(("working","finalized","mapped"))

@studentApp.route('/writingActivity1/browse',methods=["GET"])
def renderEssayDraftBrowser():
    return render_template("essayRevisionBrowser.html")

@studentApp.route('/loadToWrite',methods=["POST","GET"])
def loadToWrite():
    session["activeEssayID_writingActivity1"]=request.args['id']
    return redirect(url_for("writingActivity1"))

@studentApp.route('/writingActivity1/load',methods=["POST"])
def loadToWrite2():
    try:
        session["activeEssayID_writingActivity1"]=request.form.get("essayID")
        return "/writingActivity1"
    except Exception as e:
        return errorHandler(e)

@studentApp.route('/writingActivity1/load/getData',methods=["POST","GET"])
def loadEssayData():
    if request.method=="GET":
        cmEssay=cmEssayClass()
        return cmEssay._load(True)
    elif request.method=="POST":
        cmEssay=cmEssayClass(essayID=request.form.get("essayID"))
        return cmEssay._load()
    

@studentApp.route('/writingActivity1/new',methods=["GET","POST"])
def createNewEssay():
    cmEssay=cmEssayClass()
    return cmEssay._new()

@studentApp.route('/writingActivity1/finalize',methods=["GET","POST"])
def finalizeEssay():
    if request.method=="POST":
        activeEssay=request.form.get('essayID')
        cmEssay=cmEssayClass(essayID=activeEssay)
        return cmEssay._finalize(request.form.get('essayTitle'),request.form.get('essayContent'))
        
    
@studentApp.route('/writingActivity1/selectAlbum',methods=["GET","POST"])
def selectAlbum():
    if request.method=="POST":
        activeEssay=request.form.get('essayID')
        cmEssay=cmEssayClass(essayID=activeEssay)
        return cmEssay._selectAlbum(request.form.get('selectedAlbumID'))
    
@studentApp.route('/writingActivity1/getTopic',methods=["GET"])
def getTopic():
    cmEssay=cmEssayClass()
    return cmEssay._getTopic()

@studentApp.route('/writingActivity1/selectTopic',methods=["POST"])
def selectTopic():
    selectedTopic=request.form.get("selectedTopic")
    activeEssay=request.form.get('essayID')
    cmEssay=cmEssayClass(essayID=activeEssay)
    return cmEssay._selectTopic(selectedTopic)
# @app.route('/writingActivity1/photoViewingWindowHandler')
# def photoViewingWindowHandler():
#     cmEssay=cmEssayClass()
#     return render_template('photoViewingWindowHandler.html',album=cmEssay.album)
























#concept map activity

@studentApp.route('/essayBrowserMap',methods=["GET"])
def essayBrowserMap():
    cmEssay=cmEssayClass()
    essayList=cmEssay._browse(("finalized","mapped",))
    return render_template('essayBrowserMap.html',essayList=essayList)

@studentApp.route('/conceptMapInteractionAI/browse',methods=["GET"])
def essayBrowserMap2():
    return render_template('essayRevisionBrowser.html')

@studentApp.route('/conceptMapInteractionAI/browse/getData',methods=["GET"])
def getDataForEssayBrowserMap():
    cmEssay=cmEssayClass()
    # try:
    #     essayList=cmEssay._browse(("finalized","mapped",),itemOnly=True)
    #     return jsonify({"items":essayList,"allowAddNew":False,"restrictions":None})
    # except Exception as e:
    #     return errorHandler(e)
    # response=cmEssay._browse(("finalized","mapped",))
    # if isinstance(response,dict):
    #     response["allowAddNew"]=False
    #     response["restricions"]=None
    # return response
    return cmEssay._browse(("finalized","mapped",),allowAddNew=False,restrictions=None)

@studentApp.route('/conceptMapInteractionAI/load',methods=["POST"])
def loadConceptMapActivity():
    try:
        session["activeEssay_AIInteraction"]=request.form.get("essayID")
        return "/conceptMapInteractionAI"
    except Exception as e:
        return errorHandler(e)

# @app.route('/loadToAIInteraction',methods=["GET"])
# def getActiveEssayForAIInteraction():
#     selectedID=request.args['id']
#     session["activeEssay_AIInteraction"]=selectedID
#     return redirect("/conceptMapInteractionAI")

@studentApp.route("/conceptMapInteractionAI")
def conceptMapInteractionAI():
    if "activeEssay_AIInteraction" in session:
        return render_template('map.html')
    else:
        return redirect("/conceptMapInteractionAI/browse")

#need to fix this function
@studentApp.route("/conceptMapInteractionAI/loadEssay")
def loadEssay_conceptMapInteractionAI():
    cmEssay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
    cmEssay._load()
    return jsonify({'essayTitle':cmEssay.essayTitle,"essayContent":cmEssay.essayContent,"essayCover":cmEssay.album.coverPhoto})

@studentApp.route('/conceptMapInteractionAI/loadConceptMap',methods=["GET","POST"])
def loadConceptMap():
    conceptMap=conceptMapClass()
    return conceptMap._new_load()

@studentApp.route('/conceptMapInteractionAI/loadExpertConceptMap',methods=["GET","POST"])
def loadExpertConceptMap():
    expertConceptMap=expertConceptMapClass()
    return expertConceptMap._new_load()

@studentApp.route('/ConceptMapInteractionAI/loadExpertEssay',methods=["GET"])
def loadExpertEssay():
    expertEssay=cmExpertEssayClass()
    return expertEssay._new_load()

@studentApp.route("/conceptMapInteractionAI/getMapInfo",methods=["POST"])
def getMapInfo():
    selectedID=request.form.get('nodeID')
    selectedMapID=request.form.get('mapID')
    node=nodeClass(selectedID)
    return node._loadInfo(session["username"],selectedMapID)
    # print(selectedID,selectedMapID)
    # nodeInfo="sample"
    # return jsonify({"nodeInfo":nodeInfo})

@studentApp.route("/ConceptMapInteractionAI/regenerateMapInfo",methods=["GET"])
def regenerateMapInfo():
    expertConceptMap=expertConceptMapClass()
    expertConceptMap._new_load()
    expertConceptMap.generateNodeInfo()
    return Response(status=204)

@studentApp.route("/ConceptMapInteractionAI/loadNote",methods=["GET"])
def loadNote():
    smartNote=noteClass()
    return smartNote._new_load()

@studentApp.route("/smartNote/submitAIAnswer",methods=["POST"])
def submitAIAnswer():
    answer=request.form.get('answer')
    questionID=request.form.get('questionID')
    smartNote=noteClass()
    # response=smartNote._giveResponse(questionID,answer)
    # return jsonify({"response":response})
    return smartNote._giveResponse(questionID,answer)

@studentApp.route("/smartNote/saveFreenote",methods=["POST"])
def submitFreeNote():
    freeNoteContent=request.form.get('freeNoteContent')
    sectionID=request.form.get('sectionID')
    smartNote=noteClass()
    
    return smartNote._saveFreeNote(sectionID=sectionID,freeNoteContent=freeNoteContent)









#essay revision
@studentApp.route("/essayRevision/browse",methods=["GET"])
def renderEssayRevisionBrowser():
    return render_template("essayRevisionBrowser.html")

@studentApp.route("/essayRevision/browse/getData",methods=["GET"])
def essayRevisionBrowser():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._browse()

@studentApp.route("/essayRevision/browse/draft",methods=["GET"])
def essayRevisionBrowseDraft():
    cmEssay=cmEssayClass()
    if session["userType"]=="EG":
        return cmEssay._browse(("mapped",),itemOnly=True)
    elif session["userType"]=="CG1":
        return cmEssay._browse(("finalized",),itemOnly=True)

@studentApp.route("/essayRevision",methods=["POST","GET"])
def essayRevision():
    if "activeEssayRevision" in session and session["activeEssayRevision"] is not None:
        return render_template("essayRevision.html",allowWrite=True)
    else:
        return redirect("/essayRevision/browse")

@studentApp.route("/essayRevision/load/getData",methods=["GET"])
def essayRevisionLoad():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._load()

@studentApp.route("/essayRevision/load",methods=["POST"])
def essayRevisionLoadToSession():
    try:
        session["activeEssayRevision"]=request.form.get("essayID")
        return "/essayRevision"
    except Exception as e:
        return errorHandler(e)

@studentApp.route("/essayRevision/new",methods=["GET"])
def essayRevisionNew():
    cmEssayRevision=cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    # cmEssayRevision._new()
    # session["activeEssayRevision"]=cmEssayRevision.essayRevisionID
    # return "/essayRevision"
    return cmEssayRevision._new()

@studentApp.route("/essayRevision/selectDraft",methods=["POST"])
def essayRevisionSelectDraft():
    draftEssayID=request.form.get("draftEssayID")
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._selectDraft(draftEssayID)

@studentApp.route("/essayRevision/save",methods=["POST"])
def essayRevisionSave():
    activeRevision=request.form.get('essayRevisionID')
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=activeRevision)
    draftEssayID=request.form.get("draftEssayID")
    currentEssayRevisionContent=request.form.get("currentEssayRevisionContent")
    currentNoteContent=request.form.get("currentNoteContent")
    response=cmEssayRevision._save(draftEssayID,currentEssayRevisionContent,currentNoteContent)
    return response

@studentApp.route("/essayRevision/finalize",methods=["POST"])
def essayRevisionFinalize():
    activeRevision=request.form.get('essayRevisionID')
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=activeRevision)
    response=cmEssayRevision._finalize()
    return response

@studentApp.route("/essayRevision/syncNote",methods=["GET"])
def essayRevisionSyncNote():
    cmEssayRevision=cmEssayRevisionClass_EG()
    cmEssayRevision._load()
    newNote=cmEssayRevision.constructSmartNotes()
    return jsonify(newNote)


#peer browsing
@studentApp.route("/friendEssay/browse",methods=["GET"])
def renderPeerEssayRevisionBrowser():
    return render_template("essayRevisionBrowser.html")

@studentApp.route("/friendEssay/browse/getData",methods=["GET","POST"])
def essayPeerRevisionBrowser():
    if "topRecommendation" in request.form:
        topRecommendation=request.form.get("topRecommendation")
    else:
        topRecommendation=False
    
    try:
        cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    except:
        return jsonify({"items":[],"allowAddNew":False})

    return cmEssayRevision._peerBrowse(topRecommendation)

        

@studentApp.route("/friendEssay/<essayRevisionID>",methods=["GET"])
def essaypeerRevision(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)

    if cmEssayRevision._checkAvailability():
        return render_template("essayRevision.html",allowWrite=False)
    else:
        abort(404)

@studentApp.route("/friendEssay/<essayRevisionID>/load/getData",methods=["GET"])
def essayPeerRevisionLoad(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    return cmEssayRevision._load(allowWrite=False)

@studentApp.route("/friendEssay/<essayRevisionID>/increaseViewCount",methods=["GET"])
def essayPeerRevisionViewCounter(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    return cmEssayRevision._increaseViewCount()




#tools
@studentApp.route("/pre-test",methods=["GET"])
def preTestRender():
    if current_app.config["preTestOpen"] and session["preTestDone"]==False:
        return render_template("abilityTest.html",testType="pre-test")
    else:
        return redirect("/")
    
@studentApp.route("/pre-test/getWritingPrompt",methods=["GET"])
def preTestWritingPrompt():
    if current_app.config["preTestOpen"] and session["preTestDone"]==False:
        preTest=preTestClass()
        return preTest._getWritingPrompt(session['username'])
    else:
        return redirect("/")

@studentApp.route("/pre-test/submit",methods=["POST"])
def preTestSubmit():
    if current_app.config["preTestOpen"] and session["preTestDone"]==False:
        essayContent=request.form.get("essayContent")
        preTest=preTestClass()
        return preTest._submitEssay(essayContent)
    else:
        return redirect("/")

@studentApp.route("/post-test",methods=["GET"])
def postTestRender():
    postTest=postTestClass()
    postTest._checkOpenStatus(userGroup=session["userGroup"],username=session["username"],userType=session["userType"])
    if not session["postTestDone"] and postTest.postTestOpen:
        return render_template("abilityTest.html",testType="post-test")
    else:
        return abort(403)

@studentApp.route("/post-test/getWritingPrompt",methods=["GET"])
def postTestWritingPrompt():
    postTest=postTestClass()
    return postTest._getWritingPrompt(session['username'])

@studentApp.route("/post-test/submit",methods=["POST"])
def postTestSubmit():
    postTest=postTestClass()
    postTest._checkOpenStatus(userGroup=session["userGroup"],username=session["username"],userType=session["userType"])
    if not session["postTestDone"] and postTest.postTestOpen:
        essayContent=request.form.get("essayContent")
        return postTest._submitEssay(essayContent)
    else:
        return "Request forbidden, post-test has been closed",403
    

@studentApp.route("/help",methods=["GET"])
def help():
    return render_template("help.html")

@studentApp.route("/about",methods=["GET"])
def about():
    return render_template("about.html")
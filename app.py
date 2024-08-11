from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort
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


app = Flask(__name__)
app.config['SECRET_KEY']=configFile.flaskAppConfig["secretKey"]

app.jinja_env.trim_blocks = True
app.jinja_env.lstrip_blocks = True

#database configurations
app.config['MYSQL_HOST']=configFile.databaseConfiguration["dbHost"]
app.config['MYSQL_USER']=configFile.databaseConfiguration["dbUser"]
app.config['MYSQL_PASSWORD']=configFile.databaseConfiguration["password"]
app.config['MYSQL_DB']=configFile.databaseConfiguration["database"]
# app.config['SESSION_COOKIE_SAMESITE'] = "Lax"



#file storage configuration
app.config['UPLOAD_FOLDER'] = configFile.fileStorageConfig["rootFolder"]


#class initialization
app.config["database"]=MySQL(app)

cmEssayRevisionClass={"EG":cmEssayRevisionClass_EG,'CG1':cmEssayRevisionClass_CG1}
print("app has been started")


app.config["appName"]=configFile.appInfo["appName"]
app.config["appVersion"]=configFile.appInfo["appVersion"]

app.config["learningActivities"]=configFile.experimentalConfig["learningActivities"]

app.config["preTestOpen"]=configFile.experimentalConfig["preTestOpen"]
app.config["postTestOpen"]=configFile.experimentalConfig["postTestOpen"]

#utilities


# @app.before_request
# def make_session_permanent():
#     session.permanent = False

@app.before_request
def checkLogin():
    if "logged_in" not in session or session['logged_in']==False:
        if not request.path.startswith('/static') and request.endpoint != 'login' and request.endpoint != 'loginSubmit' and request.path.startswith("/adminTools"):
            return redirect(url_for('login'))

@app.before_request
def checkUserTypePermission():
    for learningActivity in app.config["learningActivities"]:
        if request.path==learningActivity["url"]:
            if "userType" in session and session["userType"] not in learningActivity["participants"]:
                abort(403)

@app.before_request
def checkPreTestStat():
    if "preTestDone" in session and session["preTestDone"]==False and request.path not in ["/","/logout"] and not request.path.startswith('/static') and not request.path.startswith("/pre-test") and not request.path.startswith("/cmphotos"):
        if request.path.startswith("/friendEssay"):
            return Response(status=403)
        return redirect("/pre-test")


@app.before_request
def activityLogging_():
    if not request.path.startswith('/static') and not request.path.startswith('/cmphotos') and not app.debug:
        ip = request.remote_addr
        username = session.get("username", "Not logged in")
        formData = request.form.to_dict() if request.form else "No form data"

        logDetail={"ip":ip,"username":username,"requestPath":request.path,"requestMethod":request.method,"formData":formData}
        activityLogging(logDetail)


@app.route('/cmphotos/<filename>')
def retreiveImage(filename):
    return send_from_directory(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"]), filename)



@app.route("/adminTools/reenableDB")
def reEnableDB():
    print(type(request.args.get("passwd")))
    if request.args.get("passwd") and int(request.args.get("passwd"))==configFile.flaskAppConfig["dbReActivationPin"]:
        if "database" not in app.config or app.config["database"] is None:
            app.config["database"]=MySQL(app)
        return redirect("/")
    else:
        abort(403)


@app.errorhandler(Exception)
def globalErrorHandling(e):
    if isinstance(e, HTTPException):
        # For HTTP errors, render the 404NotFound.html template with the error
        image={404:"https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/14.webp",403:"https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/7.webp",500:"https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/10.webp"}
        errorImage=image[e.code] if e.code in image else "https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/8.webp"
        print(type(e.code))
        return render_template("httpError.html", error=e,errorImage=errorImage), e.code
    else:
        # For non-HTTP errors, use your existing errorHandler function
        return errorHandler(e)


#user and home
@app.route('/')
def home():
    abilityTest=abilityTestClass()
    abilityTestStatus=abilityTest.getAbilityTestStatus()

    return render_template("dashboard.html",abilityTestStatus=abilityTestStatus)

    
@app.route("/login",methods=["GET"])
def login():
    return render_template("login.html")

@app.route("/login/submit",methods=["POST"])
def loginSubmit():
    username=request.form.get("username")
    print(username)
    cmUser=cmUserClass()
    return cmUser._login(username)

@app.route("/logout")
def logout():
    cmUser=cmUserClass()
    cmUser._logout()
    return redirect(url_for("login"))


#album activity

@app.route("/albumCompose/new",methods=["GET"])
def newAlbum():
    cmAlbum=cmAlbumClass()
    cmAlbum._initializeModel()
    return cmAlbum._new()

@app.route("/myalbum/loadRawAlbum",methods=["GET","POST"])
def loadRawAlbum():
    if request.form.get("albumID"):
        albumID=request.form.get("albumID")
        if albumID is not None:
            cmAlbum=cmAlbumClass(albumID=albumID)
    else:
        cmAlbum=cmAlbumClass()
    return cmAlbum._load()

@app.route('/albumCompose/load',methods=["POST","GET"])
def albumComposeLoad2():
    try:
        cmAlbum=cmAlbumClass()
        cmAlbum._initializeModel()
        time.sleep(0.75)
        session["activeAlbumID"]=request.form.get("albumID")
        return "/albumCompose"
    except Exception as e:
        return errorHandler(e)

@app.route('/albumCompose/browse',methods=["GET","POST"])
def albumComposeBrowse2():
    return render_template("essayRevisionBrowser.html")

@app.route('/albumCompose/browse/getData',methods=["GET"])
def albumComposeBrowse2GetData():
    cmAlbum=cmAlbumClass()
    #albumList=cmAlbum._browse(("working","good"))
    #return jsonify({"items":albumList,"allowAddNew":True,"restrictions":None,"cardType":"album","filters":["albumName"]})
    return cmAlbum._browse(("working","good"))

@app.route('/albumCompose',methods=["GET","POST"])
def albumCompose():
    if "activeAlbumID" in session:
        return render_template('albumCompose.html')
    else:
        return redirect(url_for("browseAlbum"))

@app.route('/albumCompose/uploadPhoto',methods=["GET","POST"])
def uploadPhoto():
    cmAlbum=cmAlbumClass()
    if request.method=="POST":
        if 'photoFile' not in request.files:
            return redirect(request.url)
        photoFile= request.files['photoFile']

        return cmAlbum._uploadPhoto(photoFile)

@app.route('/albumCompose/saveEditDescription',methods=["GET","POST"])
def saveEditDescription():
    
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        # return cmAlbum.photos[targetedPhotoID]._saveEditDescription(request.form.get('photoDescription_byStudent'))
        return cmphoto._saveEditDescription(request.form.get('photoDescription_byStudent'))

@app.route('/albumCompose/setCover',methods=["GET","POST"])
def setCover():
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        return cmphoto._setCover()

@app.route('/albumCompose/updateAlbumName',methods=["GET","POST"])
def updateAlbumName():
    cmAlbum=cmAlbumClass()
    if request.method=="POST":
        return cmAlbum._updateAlbumName(request.form.get('albumName'))

@app.route('/albumCompose/deletePhoto',methods=["DELETE"])
def deletePhoto():
    if request.method=="DELETE":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        return cmphoto._deletePhoto()

@app.route('/myalbums/browseGood',methods=["GET","POST"])
def browseAlbum2():
    cmAlbum=cmAlbumClass()
    return cmAlbum._browse(("good",),itemOnly=True)


#writing activity 1

@app.route('/writingActivity1')
def writingActivity1():
    # cmEssay=cmEssayClass()
    # cmAlbum=cmAlbumClass()
    # cmEssay._load()  
    #return render_template('writingActivity1.html',essayTitle=cmEssay.essayTitle,essayContent=cmEssay.essayContent,albumList=cmAlbum._browse(("good",)), album=cmEssay.album)
    return render_template('writingActivity1.html')

@app.route('/writingActivity1/save',methods=["GET","POST"])
def essaySave():
    if request.method=="POST":
        cmEssay=cmEssayClass()  
        return cmEssay._save(request.form.get('essayTitle'),request.form.get('essayContent'))

@app.route('/writingActivity1/browse/getData',methods=["GET"])
def EssayDraftBrowser():
    cmEssay=cmEssayClass()
    # essayList=cmEssay._browse(("working","finalized","mapped"))
    # return jsonify({"items":essayList,"allowAddNew":True,"restrictions":["mapped"]})
    return cmEssay._browse(("working","finalized","mapped"))

@app.route('/writingActivity1/browse',methods=["GET"])
def renderEssayDraftBrowser():
    return render_template("essayRevisionBrowser.html")

@app.route('/loadToWrite',methods=["POST","GET"])
def loadToWrite():
    session["activeEssayID_writingActivity1"]=request.args['id']
    return redirect(url_for("writingActivity1"))

@app.route('/writingActivity1/load',methods=["POST"])
def loadToWrite2():
    try:
        session["activeEssayID_writingActivity1"]=request.form.get("essayID")
        return "/writingActivity1"
    except Exception as e:
        return errorHandler(e)

@app.route('/writingActivity1/load/getData',methods=["POST","GET"])
def loadEssayData():
    if request.method=="GET":
        cmEssay=cmEssayClass()
    elif request.method=="POST":
        cmEssay=cmEssayClass(essayID=request.form.get("essayID"))
    return cmEssay._load()

@app.route('/writingActivity1/new',methods=["GET","POST"])
def createNewEssay():
    cmEssay=cmEssayClass()
    return cmEssay._new()

@app.route('/writingActivity1/finalize',methods=["GET","POST"])
def finalizeEssay():
    if request.method=="POST":
        cmEssay=cmEssayClass()
        return cmEssay._finalize(request.form.get('essayTitle'),request.form.get('essayContent'))
        
    
@app.route('/writingActivity1/selectAlbum',methods=["GET","POST"])
def selectAlbum():
    if request.method=="POST":
        cmEssay=cmEssayClass()
        return cmEssay._selectAlbum(request.form.get('selectedAlbumID'))
    
@app.route('/writingActivity1/getTopic',methods=["GET"])
def getTopic():
    cmEssay=cmEssayClass()
    return cmEssay._getTopic()

@app.route('/writingActivity1/selectTopic',methods=["POST"])
def selectTopic():
    selectedTopic=request.form.get("selectedTopic")
    cmEssay=cmEssayClass()
    return cmEssay._selectTopic(selectedTopic)
# @app.route('/writingActivity1/photoViewingWindowHandler')
# def photoViewingWindowHandler():
#     cmEssay=cmEssayClass()
#     return render_template('photoViewingWindowHandler.html',album=cmEssay.album)
























#concept map activity

@app.route('/essayBrowserMap',methods=["GET"])
def essayBrowserMap():
    cmEssay=cmEssayClass()
    essayList=cmEssay._browse(("finalized","mapped",))
    return render_template('essayBrowserMap.html',essayList=essayList)

@app.route('/conceptMapInteractionAI/browse',methods=["GET"])
def essayBrowserMap2():
    return render_template('essayRevisionBrowser.html')

@app.route('/conceptMapInteractionAI/browse/getData',methods=["GET"])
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

@app.route('/conceptMapInteractionAI/load',methods=["POST"])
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

@app.route("/conceptMapInteractionAI")
def conceptMapInteractionAI():
    if "activeEssay_AIInteraction" in session:
        return render_template('map.html')
    else:
        return redirect("/conceptMapInteractionAI/browse")

#need to fix this function
@app.route("/conceptMapInteractionAI/loadEssay")
def loadEssay_conceptMapInteractionAI():
    cmEssay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
    cmEssay._load()
    return jsonify({'essayTitle':cmEssay.essayTitle,"essayContent":showDIV(cmEssay.essayContent),"essayCover":cmEssay.album.coverPhoto})

@app.route('/ConceptMapInteractionAI/loadConceptMap',methods=["GET","POST"])
def loadConceptMap():
    conceptMap=conceptMapClass()
    return conceptMap._new_load()

@app.route('/ConceptMapInteractionAI/loadExpertConceptMap',methods=["GET","POST"])
def loadExpertConceptMap():
    expertConceptMap=expertConceptMapClass()
    return expertConceptMap._new_load()

@app.route('/ConceptMapInteractionAI/loadExpertEssay',methods=["GET"])
def loadExpertEssay():
    expertEssay=cmExpertEssayClass()
    return expertEssay._new_load()

@app.route("/ConceptMapInteractionAI/getMapInfo",methods=["POST"])
def getMapInfo():
    selectedID=request.form.get('nodeID')
    node=nodeClass(selectedID)
    nodeName,nodeInfo=node._loadInfo()
    return jsonify({"nodeName":nodeName,"nodeInfo":nodeInfo})

@app.route("/ConceptMapInteractionAI/loadNote",methods=["GET"])
def loadNote():
    smartNote=noteClass()
    return smartNote._new_load()

@app.route("/smartNote/submitAIAnswer",methods=["POST"])
def submitAIAnswer():
    answer=request.form.get('answer')
    questionID=request.form.get('questionID')
    smartNote=noteClass()
    # response=smartNote._giveResponse(questionID,answer)
    # return jsonify({"response":response})
    return smartNote._giveResponse(questionID,answer)

@app.route("/smartNote/saveFreenote",methods=["POST"])
def submitFreeNote():
    freeNoteContent=request.form.get('freeNoteContent')
    sectionID=request.form.get('sectionID')
    smartNote=noteClass()
    
    return smartNote._saveFreeNote(sectionID=sectionID,freeNoteContent=freeNoteContent)









#essay revision
@app.route("/essayRevision/browse",methods=["GET"])
def renderEssayRevisionBrowser():
    return render_template("essayRevisionBrowser.html")

@app.route("/essayRevision/browse/getData",methods=["GET"])
def essayRevisionBrowser():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._browse()

@app.route("/essayRevision/browse/draft",methods=["GET"])
def essayRevisionBrowseDraft():
    cmEssay=cmEssayClass()
    if session["userType"]=="EG":
        return cmEssay._browse(("mapped",),itemOnly=True)
    elif session["userType"]=="CG1":
        return cmEssay._browse(("finalized",),itemOnly=True)

@app.route("/essayRevision",methods=["POST","GET"])
def essayRevision():
    if "activeEssayRevision" in session and session["activeEssayRevision"] is not None:
        return render_template("essayRevision.html",allowWrite=True)
    else:
        return redirect("/essayRevision/browse")

@app.route("/essayRevision/load/getData",methods=["GET"])
def essayRevisionLoad():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._load()

@app.route("/essayRevision/load",methods=["POST"])
def essayRevisionLoadToSession():
    try:
        session["activeEssayRevision"]=request.form.get("essayID")
        return "/essayRevision"
    except Exception as e:
        return errorHandler(e)

@app.route("/essayRevision/new",methods=["GET"])
def essayRevisionNew():
    cmEssayRevision=cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    # cmEssayRevision._new()
    # session["activeEssayRevision"]=cmEssayRevision.essayRevisionID
    # return "/essayRevision"
    return cmEssayRevision._new()

@app.route("/essayRevision/selectDraft",methods=["POST"])
def essayRevisionSelectDraft():
    draftEssayID=request.form.get("draftEssayID")
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._selectDraft(draftEssayID)

@app.route("/essayRevision/save",methods=["POST"])
def essayRevisionSave():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    draftEssayID=request.form.get("draftEssayID")
    currentEssayRevisionContent=request.form.get("currentEssayRevisionContent")
    currentNoteContent=request.form.get("currentNoteContent")
    response=cmEssayRevision._save(draftEssayID,currentEssayRevisionContent,currentNoteContent)
    return response

@app.route("/essayRevision/finalize",methods=["GET"])
def essayRevisionFinalize():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    response=cmEssayRevision._finalize()
    return response


#peer browsing
@app.route("/friendEssay/browse",methods=["GET"])
def renderPeerEssayRevisionBrowser():
    return render_template("essayRevisionBrowser.html")

@app.route("/friendEssay/browse/getData",methods=["GET","POST"])
def essayPeerRevisionBrowser():
    if "topRecommendation" in request.form:
        topRecommendation=request.form.get("topRecommendation")
    else:
        topRecommendation=False
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._peerBrowse(topRecommendation)

@app.route("/friendEssay/<essayRevisionID>",methods=["POST","GET"])
def essaypeerRevision(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    try:
        if cmEssayRevision._checkAvailability():
            return render_template("essayRevision.html",allowWrite=False)
        else:
            abort(404)
    except Exception as e:
        print(e)
        abort(500)

@app.route("/friendEssay/<essayRevisionID>/load/getData",methods=["GET"])
def essayPeerRevisionLoad(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    return cmEssayRevision._load(allowWrite=False)

@app.route("/friendEssay/<essayRevisionID>/increaseViewCount",methods=["GET"])
def essayPeerRevisionViewCounter(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    return cmEssayRevision._increaseViewCount()




#tools
@app.route("/pre-test",methods=["GET"])
def preTestRender():
    if app.config["preTestOpen"] and session["preTestDone"]==False:
        return render_template("abilityTest.html",testType="pre-test")
    else:
        return redirect("/")
    
@app.route("/pre-test/getWritingPrompt",methods=["GET"])
def preTestWritingPrompt():
    if app.config["preTestOpen"] and session["preTestDone"]==False:
        preTest=preTestClass()
        return preTest._getWritingPrompt()
    else:
        return redirect("/")

@app.route("/pre-test/submit",methods=["POST"])
def preTestSubmit():
    if app.config["preTestOpen"] and session["preTestDone"]==False:
        essayContent=request.form.get("essayContent")
        preTest=preTestClass()
        return preTest._submitEssay(essayContent)
    else:
        return redirect("/")

@app.route("/post-test",methods=["GET"])
def postTestRender():
    if app.config["postTestOpen"] and session["postTestDone"]==False:
        return render_template("abilityTest.html",testType="post-test")
    else:
        return redirect("/")

@app.route("/post-test/getWritingPrompt",methods=["GET"])
def postTestWritingPrompt():
    if app.config["postTestOpen"] and session["postTestDone"]==False:
        postTest=postTestClass()
        return postTest._getWritingPrompt()
    else:
        return redirect("/")

@app.route("/post-test/submit",methods=["POST"])
def postTestSubmit():
    if app.config["postTestOpen"] and session["postTestDone"]==False:
        essayContent=request.form.get("essayContent")
        preTest=preTestClass()
        return preTest._submitEssay(essayContent)
    else:
        return redirect("/")

@app.route("/help",methods=["GET"])
def help():
    return render_template("help.html")

@app.route("/about",methods=["GET"])
def about():
    return render_template("about.html")

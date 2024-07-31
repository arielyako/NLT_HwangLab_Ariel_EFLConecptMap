from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response
from flask_mysqldb import MySQL
from MySQLdb._exceptions import OperationalError
import time
from flask import g
from cmFunction.commonFunction import showDIV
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

from cmFunction.guidedInteraction import cmGuidedInteractionHandlerClass,cmGuidedInteractionClass
import concurrent.futures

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
mysql=MySQL(app)
app.config["database"]=mysql

cmEssayRevisionClass={"EG":cmEssayRevisionClass_EG,'CG1':cmEssayRevisionClass_CG1}
print("app has been started")


app.config["appName"]=configFile.appInfo["appName"]
app.config["appVersion"]=configFile.appInfo["appVersion"]
app.config["learningActivities"]=configFile.experimentalConfig["learningActivities"]

#utilities

# @app.before_request
# def make_session_permanent():
#     session.permanent = False

@app.before_request
def checkLogin():
    if "logged_in" not in session or session['logged_in']==False:
        if not request.path.startswith('/static') and request.endpoint != 'login' and request.endpoint != 'loginSubmit':
            return redirect(url_for('login'))

@app.before_request
def checkUserTypePermission():
    if "userType" in session and session["userType"]=="CG1":
        if request.path.startswith("/conceptMapInteractionAI"):
            return redirect("/")


@app.route('/cmphotos/<filename>')
def retreiveImage(filename):
    return send_from_directory(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"]), filename)










#user and home
@app.route('/')
def home():
    if session.get('logged_in')==None:
        return redirect(url_for("login"))
    else:
        return render_template("dashboard.html")

# @app.route('/toggleTheme',methods=['GET','POST'])
# def toggleTheme():
#     cmUser=cmUserClass()
#     return cmUser._toggleTheme()
    
@app.route("/login",methods=["GET"])
def login():
    # cmUser=cmUserClass()
    # if request.method=="POST":
    #     cmUser._login(request.form['username'])

    # if session.get('logged_in')==True:
    #     return redirect(url_for("home"))
    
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




#browsing







#album activity


@app.route('/myalbums',methods=["GET","POST"])
def browseAlbum():
    cmAlbum=cmAlbumClass()
    albumList=cmAlbum._browse(("working","good"))
    return render_template('albumBrowser.html',albumList=albumList)

@app.route('/myalbums/browseGood',methods=["GET","POST"])
def browseAlbum2():
    cmAlbum=cmAlbumClass()
    albumList=cmAlbum._browse(("good",))
    return jsonify(albumList)

@app.route("/newAlbum",methods=["GET","POST"])
def newAlbum():
    cmAlbum=cmAlbumClass()
    cmAlbum._initializeModel()
    cmAlbum._browse(("working","good"))
    cmAlbum._new()
    return redirect(url_for("albumCompose"))

@app.route('/loadAlbum',methods=["POST","GET"])
def loadAlbum():
    cmAlbum=cmAlbumClass()
    cmAlbum._initializeModel()
    time.sleep(0.75)
    session["activeAlbumID"]=request.args['albumID']
    return redirect(url_for("albumCompose"))

@app.route("/myalbum/loadRawAlbum",methods=["GET","POST"])
def loadRawAlbum():
    if request.form.get("albumID"):
        albumID=request.form.get("albumID")
        if albumID is not None:
            cmAlbum=cmAlbumClass(albumID=albumID)
    else:
        cmAlbum=cmAlbumClass()
    cmAlbum._load()
    return jsonify(jsons.dump(cmAlbum))

@app.route('/albumCompose/load',methods=["POST","GET"])
def albumComposeLoad2():
    cmAlbum=cmAlbumClass()
    cmAlbum._initializeModel()
    time.sleep(0.75)
    session["activeAlbumID"]=request.form.get("albumID")
    return "/albumCompose"

@app.route('/albumCompose/browse',methods=["GET","POST"])
def albumComposeBrowse2():
    return render_template("essayRevisionBrowser.html")

@app.route('/albumCompose/browse/getData',methods=["GET"])
def albumComposeBrowse2GetData():
    cmAlbum=cmAlbumClass()
    albumList=cmAlbum._browse(("working","good"))
    return jsonify({"items":albumList,"allowAddNew":True,"restrictions":None,"cardType":"album","filters":["albumName"]})

@app.route('/albumCompose',methods=["GET","POST"])
def albumCompose():
    cmAlbum=cmAlbumClass()
    if "activeAlbumID" in session:
        cmAlbum._load()
        return render_template('albumCompose.html')
    else:
        return redirect(url_for("browseAlbum"))

#add random line to test git push after transfer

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

@app.route('/albumCompose/deletePhoto',methods=["GET","POST"])
def deletePhoto():
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        cmphoto=cmPhotoClass(photoID=targetedPhotoID)
        return cmphoto._deletePhoto()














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
    essayList=cmEssay._browse(("working","finalized","mapped"))
    return jsonify({"items":essayList,"allowAddNew":True,"restrictions":["mapped"]})

@app.route('/writingActivity1/browse',methods=["GET"])
def renderEssayDraftBrowser():
    return render_template("essayRevisionBrowser.html")

@app.route('/loadToWrite',methods=["POST","GET"])
def loadToWrite():
    session["activeEssayID_writingActivity1"]=request.args['id']
    return redirect(url_for("writingActivity1"))

@app.route('/writingActivity1/load',methods=["POST"])
def loadToWrite2():
    session["activeEssayID_writingActivity1"]=request.form.get("essayID")
    return "/writingActivity1"

@app.route('/writingActivity1/load/getData',methods=["GET"])
def loadEssayData():
    cmEssay=cmEssayClass()
    return cmEssay._load()

@app.route('/writingActivity1/new',methods=["GET","POST"])
def createNewEssay():
    cmEssay=cmEssayClass()
    cmEssay._new()
    session["activeEssayID_writingActivity1"]=cmEssay.essayID
    return "/writingActivity1"

@app.route('/writingActivity1/finalize',methods=["GET","POST"])
def finalizeEssay():
    if request.method=="POST":
        cmEssay=cmEssayClass()
        cmEssay._finalize(request.form.get('essayTitle'),request.form.get('essayContent'))
        return Response(status=204)
    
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
    essayList=cmEssay._browse(("finalized","mapped",))
    return jsonify({"items":essayList,"allowAddNew":False,"restrictions":None})

@app.route('/conceptMapInteractionAI/load',methods=["POST"])
def loadConceptMapActivity():
    session["activeEssay_AIInteraction"]=request.form.get("essayID")
    return "/conceptMapInteractionAI"

# @app.route('/loadToAIInteraction',methods=["GET"])
# def getActiveEssayForAIInteraction():
#     selectedID=request.args['id']
#     session["activeEssay_AIInteraction"]=selectedID
#     return redirect("/conceptMapInteractionAI")

@app.route("/conceptMapInteractionAI")
def conceptMapInteractionAI():
    return render_template('map.html')

@app.route("/conceptMapInteractionAI/loadEssay")
def loadEssay_conceptMapInteractionAI():
    cmEssay=cmEssayClass(essayID=session["activeEssay_AIInteraction"])
    cmEssay._load()
    return jsonify({'essayTitle':cmEssay.essayTitle,"essayContent":showDIV(cmEssay.essayContent),"essayCover":cmEssay.album.coverPhoto})

@app.route('/ConceptMapInteractionAI/loadConceptMap',methods=["GET","POST"])
def loadConceptMap():
    # testVar={
    #         "name": "my favorite food in kura sushi","color":"#3cb55c","id":"e0",
    #         "children": [
    #             {
    #                 "name": "introduction",
    #                 "color":"#3c91b5","id":"e1",
    #                 "children": [
    #                     { "name": "concept 1", "id":"e1-1","children":[{ "name": "concept 3","id":"e-1-1-1" }] },
    #                     { "name": "concept 2","id":"e1-2" }
    #                 ]
    #             },
    #             { "name": "the noodle bowl","color":"#712f80","id":"e2" },
    #             { "name": "the green tea","color":"#61a4ad","id":"e3" },
    #             { "name": "the red soup","color":"#61a4ad","id":"e4" },
    #             { "name": "conclusion","color":"#d99055", "id":"e5","children": [
    #                     { "name": "concept 1","id":"e5-1" },
    #                     { "name": "concept 2","id":"e5-2" }
    #                 ] }
    #         ]
    #     }
    # time.sleep(3)
    # session["mapID"]=1
    conceptMap=conceptMapClass()
    # conceptMap._new_load()
    conceptMap._new_load()
    return jsonify({'conceptMap':json.dumps(conceptMap.mapData)})

@app.route('/ConceptMapInteractionAI/loadExpertConceptMap',methods=["GET","POST"])
def loadExpertConceptMap():
    expertConceptMap=expertConceptMapClass()
    expertConceptMap._new_load()
    # session["expertMapID"]=expertConceptMap.mapID
    return jsonify({'expertConceptMap':json.dumps(expertConceptMap.mapData)})

@app.route('/ConceptMapInteractionAI/loadExpertEssay')
def loadExpertEssay():
    expertEssay=cmExpertEssayClass()
    expertEssay._new_load()
    return Response(status=204)

# @app.route('/ConceptMapInteractionAI/loadGuidedInteraction',methods=["POST","GET"])
# def loadGuidedInteraction():
#     if request.method=="GET":
#         cmGuidedInteractionHandler=cmGuidedInteractionHandlerClass(mysql)
#         guidedInteractionList=cmGuidedInteractionHandler._new_load(session["activeEssay_AIInteraction"]) #instead of passing from js, use session variable instead
#         return jsonify({"guidedInteractions":guidedInteractionList})

# @app.route('/ConceptMapInteractionAI/saveGuidedInteractionAnswer',methods=["POST"])
# def saveGuidedInteractionAnswer():
#     if request.method=="POST":
#         targetedGuidedInteractionId=int(request.form.get('guidedInteractionID'))
#         answer=request.form.get('guidedInteractionAnswer')

#         cmGuidedInteraction=cmGuidedInteractionClass(targetedGuidedInteractionId,None,answer,mysql)
        
#         return cmGuidedInteraction._saveAnswer()

@app.route('/ConceptMapInteractionAI/newGuidedInteraction',methods=["GET"])
def newGuidedInteraction():
    if request.method=="GET":
        cmGuidedInteractionHandler=cmGuidedInteractionHandlerClass(mysql)
        newID,newGuidedInteractionQuestion=cmGuidedInteractionHandler._new(session["activeEssay_AIInteraction"])
        return jsonify({'newID': newID, 'newGuidedInteractionQuestion':newGuidedInteractionQuestion})

@app.route("/testRoute3",methods=["POST","GET"])
def testroute3():
    selectedID=request.args['id']
    expertEssay=cmExpertEssayClass()
    expertEssay._loadReferenceEssay(selectedID)
    return expertEssay._generateExpertEssay()
    
@app.route("/testRoute4",methods=["POST","GET"])
def testroute4():
    expertEssay=cmExpertEssayClass()
    expertEssay._new_load()
    return expertEssay.expertEssayContent

@app.route("/ConceptMapInteractionAI/getMapInfo",methods=["POST"])
def getMapInfo():
    selectedID=request.form.get('nodeID')
    node=nodeClass(selectedID,mysql)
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
    response=smartNote._giveResponse(questionID,answer)
    return jsonify({"response":response})

@app.route("/smartNote/saveFreenote",methods=["POST"])
def submitFreeNote():
    freeNoteContent=request.form.get('freeNoteContent')
    sectionID=request.form.get('sectionID')
    smartNote=noteClass()
    
    return smartNote._saveFreeNote(sectionID=sectionID,freeNoteContent=freeNoteContent)

@app.route("/test10",methods=["GET"])
def testtest():
    return jsonify(session)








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
        essayList=cmEssay._browse(("mapped",))
    elif session["userType"]=="CG1":
        essayList=cmEssay._browse(("finalized",))
    return jsonify(essayList)

@app.route("/essayRevision",methods=["POST","GET"])
def essayRevision():
    if "activeEssayRevision" in session and session["activeEssayRevision"] is not None:
        return render_template("essayRevision.html")
    else:
        return redirect("/essayRevision/browse")

@app.route("/essayRevision/load/getData",methods=["GET"])
def essayRevisionLoad():
    cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    return cmEssayRevision._load()

@app.route("/essayRevision/load",methods=["POST"])
def essayRevisionLoadToSession():
    session["activeEssayRevision"]=request.form.get("essayID")
    return "/essayRevision"

@app.route("/essayRevision/new",methods=["GET"])
def essayRevisionNew():
    cmEssayRevision=cmEssayRevision=cmEssayRevisionClass[session["userType"]]()
    cmEssayRevision._new()
    session["activeEssayRevision"]=cmEssayRevision.essayRevisionID
    return "/essayRevision"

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
    return render_template("peerEssay.html")

@app.route("/friendEssay/<essayRevisionID>/load/getData",methods=["GET"])
def essayPeerRevisionLoad(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    return cmEssayRevision._load(allowWrite=False)

@app.route("/friendEssay/<essayRevisionID>/increaseViewCount",methods=["GET"])
def essayPeerRevisionViewCounter(essayRevisionID):
    cmEssayRevision=cmEssayRevisionClass[session["userType"]](essayRevisionID=essayRevisionID)
    return cmEssayRevision._increaseViewCount()

#tools
@app.route("/help",methods=["GET"])
def help():
    return render_template("help.html")

@app.route("/about",methods=["GET"])
def about():
    return render_template("about.html")

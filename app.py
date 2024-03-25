from flask import Flask, render_template as real_render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response
from flask_mysqldb import MySQL
from MySQLdb._exceptions import OperationalError
import time
from flask import g
from cmFunction.commonFunction import showDIV
import os
import json


from cmFunction import configFile

from cmFunction.userSessions import cmUserClass
from cmFunction.essay import cmEssayClass
from cmFunction.album_photo import cmAlbumClass

app = Flask(__name__)
app.config['SECRET_KEY']=configFile.flaskAppConfig["secretKey"]

#database configurations
app.config['MYSQL_HOST']=configFile.databaseConfiguration["dbHost"]
app.config['MYSQL_USER']=configFile.databaseConfiguration["dbUser"]
app.config['MYSQL_PASSWORD']=configFile.databaseConfiguration["password"]
app.config['MYSQL_DB']=configFile.databaseConfiguration["database"]

#file storage configuration
app.config['UPLOAD_FOLDER'] = configFile.fileStorageConfig["rootFolder"]

#class initialization
mysql=MySQL(app)
cmUser=cmUserClass(mysql)
cmEssay=cmEssayClass(mysql)
cmAlbum=cmAlbumClass(mysql)

print("app has been started")









#utilities
def render_template(template,**kwargs):
    kwargs.update({'username': session['username'], 'theme': session["userTheme"]})
    return real_render_template(template,**kwargs)

@app.before_request
def make_session_permanent():
    session.permanent = False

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

@app.route('/toggleTheme',methods=['GET','POST'])
def toggleTheme():
    return cmUser._toggleTheme()
    
@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        cmUser._login(request.form['username'])

    if session.get('logged_in')==True:
        return redirect(url_for("home"))
    return real_render_template("login.html")

@app.route("/logout")
def logout():
    cmUser._logout()
    return redirect(url_for("login"))






#album activity


@app.route('/myalbums',methods=["GET","POST"])
def browseAlbum():
    albumList=cmAlbum._browse(("working","good"))
    return render_template('albumBrowser.html',albumList=albumList)

@app.route("/newAlbum",methods=["GET","POST"])
def newAlbum():
    cmAlbum._initializeModel()
    cmAlbum._new()
    return redirect(url_for("albumCompose"))

@app.route('/loadAlbum',methods=["POST","GET"])
def loadAlbum():
    cmAlbum._initializeModel()
    time.sleep(0.75)
    cmAlbum._load(request.args['albumID'])
    return redirect(url_for("albumCompose"))

@app.route('/albumCompose',methods=["GET","POST"])
def albumCompose():
    return render_template('albumCompose.html',albumName=cmAlbum.albumName,photos=cmAlbum.photos)

@app.route('/albumCompose/photoListHandler',methods=["GET","POST"])
def photoListHandler():
    return render_template('photoListHandler.html',albumName=cmAlbum.albumName,photos=cmAlbum.photos.values(),requiredPhoto=cmAlbum.minPhotos)

@app.route('/albumCompose/uploadPhoto',methods=["GET","POST"])
def uploadPhoto():
    if request.method=="POST":
        if 'photoFile' not in request.files:
            return redirect(request.url)
        photoFile= request.files['photoFile']

        return cmAlbum._uploadPhoto(photoFile)

@app.route('/albumCompose/saveEditDescription',methods=["GET","POST"])
def saveEditDescription():
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        return cmAlbum.photos[targetedPhotoID]._saveEditDescription(request.form.get('photoDescription_byStudent'))

@app.route('/albumCompose/setCover',methods=["GET","POST"])
def setCover():
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        return cmAlbum.photos[targetedPhotoID]._setCover()

@app.route('/albumCompose/updateAlbumName',methods=["GET","POST"])
def updateAlbumName():
    if request.method=="POST":
        return cmAlbum._updateAlbumName(request.form.get('albumName'))

@app.route('/albumCompose/deletePhoto',methods=["GET","POST"])
def deletePhoto():
    if request.method=="POST":
        targetedPhotoID=int(request.form.get('targetedPhotoID'))
        return cmAlbum._deletePhoto(targetedPhotoID)







#writing activity 1

@app.route('/writingActivity1')
def writingActivity1():      
    return render_template('writingActivity1.html',essayTitle=cmEssay.essayTitle,essayContent=showDIV(cmEssay.essayContent),albumList=cmAlbum._browse(("good",)), album=cmEssay.album)

@app.route('/writingActivity1/save',methods=["GET","POST"])
def essaySave():
    if request.method=="POST":
        return cmEssay._save(request.form.get('essayTitle'),request.form.get('essayContent'))

@app.route('/essayBrowserWrite',methods=["GET"])
def essayBrowserWrite():
    essayList=cmEssay._browse(("working","finalized"))
    return render_template('essayBrowserWrite.html',essayList=essayList)

@app.route('/loadToWrite',methods=["POST","GET"])
def loadToWrite():
    cmEssay._load(request.args['id'])
    cmEssay._unfinalize()
    return redirect(url_for("writingActivity1"))

@app.route('/createNewEssay',methods=["GET","POST"])
def createNewEssay():
    cmEssay._new()
    return redirect(url_for("writingActivity1"))

@app.route('/writingActivity1/finalize',methods=["GET","POST"])
def finalizeEssay():
    if request.method=="POST":
        return cmEssay._finalize(request.form.get('essayTitle'),request.form.get('essayContent'))
    
@app.route('/writingActivity1/selectAlbum',methods=["GET","POST"])
def selectAlbum():
    if request.method=="POST":
        return cmEssay._selectAlbum(request.form.get('selectedAlbumID'))

@app.route('/writingActivity1/photoViewingWindowHandler')
def photoViewingWindowHandler():
    return render_template('photoViewingWindowHandler.html',album=cmEssay.album)






@app.route('/essayBrowserMap',methods=["GET"])
def essayBrowserMap():
    essayList=cmEssay._browse(("finalized",))
    return render_template('essayBrowserMap.html',essayList=essayList)

@app.route("/temporaryUITest")
def uitest():
    testVar={
            "name": "essay title","color":"#3cb55c",
            "children": [
                {
                    "name": "intro",
                    "color":"#3c91b5",
                    "children": [
                        { "name": "concept 1", "children":[{ "name": "concept 3" }] },
                        { "name": "concept 2" }
                    ]
                },
                { "name": "body 1","color":"#712f80" },
                { "name": "body 2","color":"#61a4ad" },
                { "name": "conclusion","color":"#d99055", "children": [
                        { "name": "concept 1" },
                        { "name": "concept 2" }
                    ] }
            ]
        }
    return render_template('map.html',test=json.dumps(testVar))




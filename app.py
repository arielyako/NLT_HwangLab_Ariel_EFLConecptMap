from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort, Blueprint
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException

from cmFunction import configFile
from cmFunction.commonFunction import errorHandler

from adminScripts.teacherApp import teacherApp
from adminScripts.api import adminApp
from student import studentApp
import os

mainApp = Flask(__name__)
mainApp.config['SECRET_KEY']=configFile.flaskAppConfig["secretKey"]

mainApp.jinja_env.trim_blocks = True
mainApp.jinja_env.lstrip_blocks = True

#database configurations
mainApp.config['MYSQL_HOST']=configFile.databaseConfiguration["dbHost"]
mainApp.config['MYSQL_USER']=configFile.databaseConfiguration["dbUser"]
mainApp.config['MYSQL_PASSWORD']=configFile.databaseConfiguration["password"]
mainApp.config['MYSQL_DB']=configFile.databaseConfiguration["database"]

mainApp.config["database"]=MySQL(mainApp)
# app.config['SESSION_COOKIE_SAMESITE'] = "Lax"

#file storage configuration
mainApp.config['UPLOAD_FOLDER'] = configFile.fileStorageConfig["rootFolder"]
#check the storage folder
if not os.path.exists(configFile.fileStorageConfig["rootFolder"]):
    os.makedirs(configFile.fileStorageConfig["rootFolder"])
    print('creating new root folder...')
else:
    print('data exist')
for folder in ['photoStorage','logFiles']:
    if not os.path.exists(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig[folder])):
        os.makedirs(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig[folder]))
        print(f'creating new {folder} folder...')
    else:
        print(f'{folder} exists')

mainApp.config["appName"]=configFile.appInfo["appName"]
mainApp.config["appVersion"]=configFile.appInfo["appVersion"]

mainApp.config["learningActivities"]=configFile.experimentalConfig["learningActivities"]
mainApp.config["preTestOpen"]=configFile.experimentalConfig["preTestOpen"]
mainApp.config["postTestOpen"]=configFile.experimentalConfig["postTestOpen"]
mainApp.config["tools"]=configFile.experimentalConfig["tools"]
mainApp.config["scoringRubric"]=configFile.experimentalConfig["scoringRubric"]

@mainApp.errorhandler(Exception)
def globalErrorHandling(e):
    if isinstance(e, HTTPException) and not request.path.startswith("/api"):
        # For HTTP errors, render the 404NotFound.html template with the error
        image={404:"https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/14.webp",403:"https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/7.webp",500:"https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/10.webp"}
        errorImage=image[e.code] if e.code in image else "https://storage.googleapis.com/sticker-prod/J4AagQnWMPrpcgB9S4Iu/8.webp"
        return render_template("httpError.html", error=e,errorImage=errorImage), e.code
    else:
        # For non-HTTP errors, use your existing errorHandler function
        return errorHandler(e)

@mainApp.route("/frontEndErrorCatcher",methods=["POST"])
def frontEndErrorCatcher():
    error=request.form.get("message")
    print(error)
    return Response(status=204)

@mainApp.route('/cmphotos/<filename>')
def retreiveImage(filename):
    return send_from_directory(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig["photoStorage"]), filename)

mainApp.register_blueprint(studentApp)
mainApp.register_blueprint(teacherApp,url_prefix="/teacher")
mainApp.register_blueprint(adminApp,url_prefix="/api")


if __name__ == '__main__':
    mainApp.run(debug=False, host=os.environ.get('LIGMAP_HOST_IP', '0.0.0.0'))

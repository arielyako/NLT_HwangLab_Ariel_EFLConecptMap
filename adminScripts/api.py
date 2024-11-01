from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort, Blueprint, current_app
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException
import time

import os
import sys

from adminScripts.commonAdminFunction import getIPWhitelist
from cmFunction.commonFunction import fetchToDict

# Get the current script's directory
current_directory = os.path.dirname(os.path.realpath(__file__))

# Get the parent directory
parent_directory = os.path.dirname(current_directory)

# Add the parent directory to sys.path
sys.path.insert(0, parent_directory)

from cmFunction import configFile

adminApp = Blueprint('adminApp', __name__)

@adminApp.before_request
def checkAuth():
    apiKey=request.headers.get('APIKEY')
    if (("userType" not in session or session["usertype"] not in ["superAdmin"]) and request.remote_addr not in getIPWhitelist()) and apiKey!=configFile.flaskAppConfig["secretKey"]:
        if "logged_in" in session and "userType" in session:
            time.sleep(2000000)
            abort(403)
        else:
            time.sleep(2000000)
            abort(403)

# @adminApp.before_request
# def checkLogin():
#     if "admin_logged_in" not in session and session.get("admin_logged_in")!=False and request.endpoint!="adminApp.login":
#         return redirect(url_for("adminApp.login"))

@adminApp.route("/createUser",methods=["POST"])
def createUser():
    try:
        users=request.get_json()

        #construct secret userkey
        values=[(user["username"],user["userType"],user["realName"],user["userGroup"],user["userKey"]) for user in users]

        cur=current_app.config["database"].connection.cursor()
        cur.executemany(f"insert into cmuser (username,userType,realName,userGroup,userKey) values (%s, %s, %s,%s,%s)",(values))
        current_app.config["database"].connection.commit()
        cur.close()
        return Response(status=204)
    except Exception as e:
        return jsonify({"message":e}),500

@adminApp.route("/getUserData",methods=["GET"])
def getUserData():
    cur=current_app.config["database"].connection.cursor()
    cur.execute(f"select username,realName,userKey from cmuser")
    allUser=cur.fetchall()
    allUser=fetchToDict(cur,allUser,outputMany=True)

    return jsonify(allUser)

@adminApp.route("/changeUserKeys",methods=["POST"])
def changeUserKey():
    # allUser=[user["username"] for user in allUser]

    # for user in allUser:
    #     classNum=user.split("_")[0]
    #     classNum=classNum.split("-")
    #     classNum="".join(classNum)
    users=request.get_json()
    values=[(user["userKey"],user["username"]) for user in users]
    cur=current_app.config["database"].connection.cursor()
    cur.executemany(f"update cmuser set userKey=%s where username=%s",(values))
    current_app.config["database"].connection.commit()
    cur.close()
    return Response(status=204)

@adminApp.route("/changeUserType",methods=["POST"])
def changeUserType():
    userGroupToUserType=request.get_json()
    values=None
    cur=current_app.config["database"].connection.cursor()
    cur.executemany(f"update cmuser set userType=%s where userGroup in %s",(values))
    cur.close()

@adminApp.route("/getPreTestData",methods=["GET"])
def getpreTestData():
    cur=current_app.config["database"].connection.cursor()
    cur.execute(f"""SELECT * FROM cmpretest_score
                    left join (select cmpretest.pretestID,cmuser.userType,cmuser.username from cmpretest
                            left join cmuser
                            on cmpretest.username=cmuser.username
                            ) as preTest_User
                    on cmpretest_score.pretestID=preTest_User.pretestID""")
    preTestData=cur.fetchall()
    preTestData=fetchToDict(cur,preTestData,outputMany=True)

    cur.close()

    return jsonify(preTestData)


@adminApp.route("/getPostTestData",methods=["GET"])
def getPostTestData():
    cur=current_app.config["database"].connection.cursor()
    cur.execute(f"""SELECT * FROM cmposttest_score
                    left join (select cmposttest.posttestID,cmuser.userType,cmuser.username from cmposttest
                            left join cmuser
                            on cmposttest.username=cmuser.username
                            ) as postTest_User
                    on cmposttest_score.posttestID=postTest_User.posttestID""")
    postTestData=cur.fetchall()
    postTestData=fetchToDict(cur,postTestData,outputMany=True)

    cur.close()

    return jsonify(postTestData)

@adminApp.route("/getNoPostTest",methods=["DELETE"])
def getNoPostTest():
    cur=current_app.config["database"].connection.cursor()
    query=f"""select username from cmuser where postTestDone=0"""
    cur.execute(query)
    noPostTest=cur.fetchall()

    cur.close()

@adminApp.route("/removeParticipantData",methods=["DELETE"])
def removeParticipantData():
    cur=current_app.config["database"].connection.cursor()
    #get the participant username
    userDataQuery=f"""select username,userType from cmuser where username=%s"""

    essayQuerry=f"""select essayID from cmessay where username=%s"""

    query=f"""
    select essayRevisionID from cmEssayRevision
    """

    pass

@adminApp.route("/scoreRecapCalculate")
def scoreRecapCalculate():
    pass


@adminApp.route("/login")
def login():
    return render_template("login.html")

@adminApp.route("/login/submit")
def loginSubmit():
    return Response(status=204)


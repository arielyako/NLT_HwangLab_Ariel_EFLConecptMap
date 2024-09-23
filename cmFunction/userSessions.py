from flask_mysqldb import MySQL
import time
from flask import Flask,jsonify, Response, render_template, request, session, redirect, url_for, current_app
import cmFunction.essay as essay
from MySQLdb._exceptions import OperationalError
from cmFunction.commonFunction import errorHandler

class cmUserClass():
    def __init__(self):
        if "username" in session:
            self.username=session["username"]
        else:
            self.username=None
        
        self.realName=None


    def _login(self,userKey):
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from CMuser where userKey = %s",(userKey,))
            activeUser=cur.fetchone()
            cur.close()

            if activeUser:
                session['username']=activeUser[0]
                session['logged_in']=True
                session['userType']=activeUser[1]
                session["preTestDone"]=activeUser[3]
                session["postTestDone"]=activeUser[4]
                session["userGroup"]=activeUser[5]
                
                self.username=activeUser[0]
                return jsonify({"loggedIn":True,"realName":activeUser[2]})
            else:
                return jsonify({"loggedIn":False})
        except Exception as e:
            return errorHandler(e)

    def _getUserRealName(self):
        cur=current_app.config['database'].cursor()
        cur.execute(f"select realName from cmuser where username = %s",(self.username,))
        activeUser=cur.fetchone()
        cur.close()


    def _logout(self):
        session.pop("username",None)
        session['logged_in']=False
        session.clear()

class teacherAdminClass(cmUserClass):
    def __init__(self):
        super().__init__()

    def _login(self,userKey):
        try:
            cur=current_app.config['database'].connection.cursor()
            cur.execute(f"select * from cmadminteacher where userKey = %s",(userKey,))
            activeUser=cur.fetchone()
            cur.close()

            if activeUser:
                session['username']=activeUser[0]
                session['teacher_logged_in']=True
                session['userType']=activeUser[1]
                self.username=activeUser[0]
                return jsonify({"loggedIn":True,"realName":activeUser[2]})
            else:
                return jsonify({"loggedIn":False})
        except Exception as e:
            return errorHandler(e)      

class cmSession():
    def __init__(self,username):
        self.username=username
        self.sessionID=None
    def saveSession(self):
        pass
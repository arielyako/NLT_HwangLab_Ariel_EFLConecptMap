from flask_mysqldb import MySQL
import time
from flask import Flask, render_template, request, session, redirect, url_for, current_app
import cmFunction.essay as essay
from MySQLdb._exceptions import OperationalError

class cmUserClass():
    def __init__(self):
        # self.username=username
        # self.app=app
        self.mysql=current_app.config['database']

    def _login(self,username):
        
        cur=self.mysql.connection.cursor()
        cur.execute(f"select * from CMuser where username = '{username}'")
        activeUser=cur.fetchone()
        cur.close()

        if activeUser:
            session['username']=activeUser[0]
            session['logged_in']=True
            session["userTheme"]=activeUser[2]
            

            userSession=cmSession(activeUser[0])
            userSession.saveSession()
            self.username=username


    def _logout(self):
        session.pop("username",None)
        session['logged_in']=False
        session.clear()
    
    def _toggleTheme(self):
            if session["userTheme"]=="dark":
                session["userTheme"]="light"
            else:
                session["userTheme"]="dark"
            try:
                cur=self.mysql.connection.cursor()
                cur.execute(f"update CMuser set userTheme=%s where username=%s",(session["userTheme"],session['username']))
                self.mysql.connection.commit()
                cur.close()
            except OperationalError as e:
                print("error: "+str(e))
            return session["userTheme"]
         

class cmSession():
    def __init__(self,username):
        self.username=username
        self.sessionID=None
    def saveSession(self):
        pass
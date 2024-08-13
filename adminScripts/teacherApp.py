from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort, Blueprint
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException

import os
import sys

# Get the current script's directory
current_directory = os.path.dirname(os.path.realpath(__file__))

# Get the parent directory
parent_directory = os.path.dirname(current_directory)

# Add the parent directory to sys.path
sys.path.insert(0, parent_directory)

from cmFunction import configFile

teacherApp = Blueprint('teacherApp', __name__)

def getIPWhitelist():
    IPWhitelist=["127.0.0.1"]
    return IPWhitelist

@teacherApp.before_request
def checkAuth():
    if ("userType" not in session or session["usertype"] not in ["teacher","superAdmin"]) and request.remote_addr not in getIPWhitelist():
        if "logged_in" in session and "userType" in session:
            abort(403)
        else:
            abort(403)

@teacherApp.before_request
def checkLogin():
    if "teacher_logged_in" not in session and session.get("teacher_logged_in")!=False and request.endpoint!="teacherApp.login":
        return redirect(url_for("teacherApp.login"))

@teacherApp.route("/")
def home():
    return "hello"

@teacherApp.route("/login")
def login():
    return render_template("login.html")

@teacherApp.route("/login/submit")
def loginSubmit():
    return Response(status=204)


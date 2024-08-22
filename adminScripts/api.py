from flask import Flask, render_template as render_template, request, session, redirect, url_for,jsonify, send_from_directory, Response, abort, Blueprint
from flask_mysqldb import MySQL
from werkzeug.exceptions import HTTPException

import os
import sys

from adminScripts.commonAdminFunction import getIPWhitelist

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
    apiKey=""
    if (("userType" not in session or session["usertype"] not in ["superAdmin"]) and request.remote_addr not in getIPWhitelist()) or apiKey:
        if "logged_in" in session and "userType" in session:
            abort(403)
        else:
            abort(403)

@adminApp.before_request
def checkLogin():
    if "admin_logged_in" not in session and session.get("admin_logged_in")!=False and request.endpoint!="adminApp.login":
        return redirect(url_for("adminApp.login"))

@adminApp.route("/createUser")
def home():
    return "hello"

@adminApp.route("/login")
def login():
    return render_template("login.html")

@adminApp.route("/login/submit")
def loginSubmit():
    return Response(status=204)


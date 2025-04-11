import datetime
from cmFunction import configFile
import traceback
import logging
import os
from flask import session, current_app
import re
import mysql.connector

def fetchToDict(cur,fetch,outputMany=False):
    container=[]
    for obj in fetch:
        d = {}
        for i, col in enumerate(cur.description):
            if isinstance(obj[i],datetime.datetime):
                d[col[0]] = obj[i].strftime("%Y-%m-%d %H:%M:%S")
            else:
                d[col[0]] = obj[i]
        container.append(d)
    if outputMany==False:
        if len(container)>=1:
            container=container[0]
        elif len(container)==0:
            return None
    return container


def showDIV(content):
    if content is not None:
        content = content.replace("\n", "<div>", 1).replace("\n", "</div><div>")
        # if "\n" in content: # check if there are any newlines left
        content += "</div>" # add the closing tag only if there are newlines
        return content
    else:
        return content

def imageDataHandling(photoList):
    if isinstance(photoList,list):
        for ele in photoList:
            if ele["photoDirectory"]:
                ele["photoDirectory"]=f"/cmphotos/{ele['photoDirectory']}"
            else:
                ele["photoDirectory"]=configFile.visualConfig['imagePlaceholder']
    else:
        photoList["photoDirectory"]=f"/cmphotos/{photoList['photoDirectory']}"

def remove_keys_from_dict(d, keys):
    if isinstance(d, dict):
        return {k: remove_keys_from_dict(v, keys) for k, v in d.items() if k not in keys}
    elif isinstance(d, list):
        return [remove_keys_from_dict(x, keys) for x in d]
    else:
        return d

def errorHandler(error):
    directory=os.path.join(configFile.fileStorageConfig["rootFolder"], configFile.fileStorageConfig["logFiles"], "error.log")
    # logging.basicConfig(filename=directory, level=logging.ERROR, format='%(asctime)s %(levelname)s %(message)s')
    # logging.error("Exception occurred", exc_info=True)

    # Create a specific logger for your activity logs
    errorLogger = logging.getLogger('error')
    errorLogger.setLevel(logging.ERROR)

    # Check if the logger already has handlers to avoid duplicate logs
    if not errorLogger.handlers:
        fileHandler = logging.FileHandler(directory)
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
        fileHandler.setFormatter(formatter)
        errorLogger.addHandler(fileHandler)
    
    errorLogger.error("exception: ",exc_info=True)
    traceback.print_exc()
    errorMessage=str(error)
    ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
    # Replace all IP addresses with '***.***.***.***'
    errorMessage = re.sub(ip_pattern, '***.***.***.***', errorMessage)
    return errorMessage,500

def activityLogging(logDetail):
    ip, username, formData, requestPath, requestMethod = logDetail["ip"],logDetail["username"],logDetail["formData"],logDetail["requestPath"],logDetail["requestMethod"]

    directory=os.path.join(configFile.fileStorageConfig["rootFolder"], configFile.fileStorageConfig["logFiles"], "userActivity.log")

    # Create a specific logger for your activity logs
    activityLogger = logging.getLogger('activity')
    activityLogger.setLevel(logging.INFO)

    # Check if the logger already has handlers to avoid duplicate logs
    if not activityLogger.handlers:
        fileHandler = logging.FileHandler(directory)
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
        fileHandler.setFormatter(formatter)
        activityLogger.addHandler(fileHandler)

    activityLogger.info('IP: %s, requestPath: %s, Username: %s, requestMethod: %s, FormData: %s', ip, requestPath, username, requestMethod, formData)

def constructScore(dictWithScore):
    scores={}
    scoringRubric=configFile.experimentalConfig["scoringRubric"]["fullName"]
    for rubric in scoringRubric:
        scores[rubric]=dictWithScore[rubric]
    return scores

def initialFileStorageCheck():
    if not os.path.exists(configFile.fileStorageConfig["rootFolder"]):
        print('creating new root folder...')
        os.makedirs(configFile.fileStorageConfig["rootFolder"])
    else:
        print('file storage check OK')
    for folder in ['photoStorage','logFiles']:
        if not os.path.exists(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig[folder])):
            print(f'creating new {folder} folder...')
            os.makedirs(os.path.join(configFile.fileStorageConfig["rootFolder"],configFile.fileStorageConfig[folder]))
        else:
            print(f'{folder} check OK')

def initialDbCheck():
    """
    Connects to MySQL, checks if the database exists, creates it if not,
    and executes queries from the SQL file.
    """
    dbName=configFile.databaseConfiguration["database"]
    sql_file_path=os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'database', 'ligMapDB.sql')
    mydb = None
    try:
        # Connect to MySQL without specifying a database initially
        mydb = mysql.connector.connect(
            host=configFile.databaseConfiguration["dbHost"],
            user=configFile.databaseConfiguration["dbUser"],
            password=configFile.databaseConfiguration["password"]
        )
        mycursor = mydb.cursor()

        # Check if the database exists
        mycursor.execute(f"SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = '{dbName}'")
        result = mycursor.fetchone()

        if not result:
            print(f"Database '{dbName}' does not exist. Creating....")
            mycursor.execute(f"CREATE DATABASE {dbName}")
            mydb.database = dbName  # Switch to the newly created database
            with open(sql_file_path, 'r') as f:
                sql_content = f.read()
                sql_commands = sql_content.split(';')
                for command in sql_commands:
                    command = command.strip()
                    if command:
                        mycursor.execute(command)
                mydb.commit()
                print("Queries executed successfully.")
        else:
            print(f"Database check OK")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        print('running without database')
    finally:
        if mydb and mydb.is_connected():
            mycursor.close()
            mydb.close()
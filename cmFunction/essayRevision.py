from flask import Flask, render_template, request, session, redirect, url_for,jsonify,current_app,make_response,Response
from MySQLdb._exceptions import OperationalError
import time
import json, jsons
import datetime
from cmFunction.commonFunction import fetchToDict, imageDataHandling
from cmFunction.essay import cmEssayClass
import re

# def fetchToDict(cur,fetch):
#     container=[]
#     for essay in fetch:
#         d = {}
#         for i, col in enumerate(cur.description):
#             if isinstance(essay[i],datetime.datetime):
#                 d[col[0]] = essay[i].strftime("%Y-%m-%d %H:%M:%S")
#             else:
#                 d[col[0]] = essay[i]
#         container.append(d)
#     return container

class cmEssayRevisionClass:
    def __init__(self,**kwargs):
        self.mysql=current_app.config["database"]

        if "essayRevisionID" in kwargs:
            self.essayRevisionID=kwargs["essayRevisionID"]
        elif "activeRevisionEssayID" in session:
            self.essayRevisionID=session["activeRevisionEssayID"]
        else:
            self.essayRevisionID=None


        self.draftEssay=None
        self.essayStatus=None

    def _browse():
        pass

    def _new():
        pass

    def _load(self):
        sampleDraftEssayID=6
        sampleEssayRevisionContent=[{'sectionID': '1', 'subtitle': 'sample scaffolding header 1', 'paragraph': 'sample paragraph 1 test'}, {'sectionID': '2', 'subtitle': 'sample scaffolding header 2', 'paragraph': 'sample paragraph 2'}, {'sectionID': '3', 'subtitle': 'sample scaffolding header 3', 'paragraph': 'sample paragraph 3'}, {'sectionID': '4', 'subtitle': 'sample scaffolding header 4', 'paragraph':None}, {'sectionID': '5', 'subtitle': 'sample scaffolding header 5', 'paragraph': 'sample paragraph 5'}]

        sampleNoteContent=[{'sectionID': '1', 'subtitle': 'header sample 1', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'sample question is this a question?', 'answer': 'yessss it is!', 'response': 'obviously!'}, 'checked': True}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': True}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '2', 'subtitle': 'header sample 2', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '3', 'subtitle': 'header sample 3', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '4', 'subtitle': 'header sample 4', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '5', 'subtitle': 'header sample 5', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}]

        try:
            draftEssayID=sampleDraftEssayID

            if draftEssayID is None:
                pass
            else:
                self.draftEssay=cmEssayClass(essayID=draftEssayID)
                self.draftEssay._load()
                # self.essayTitle=self.draftEssay.essayTitle
            
            
            self.essayRevisionContent=sampleEssayRevisionContent
            self.smartNotes=sampleNoteContent

            return jsonify(jsons.dump(self))
        except Exception as e:
            return str(e),500
    
    def _selectDraft(self,draftEssayID):
        try:
            self.draftEssay=cmEssayClass(essayID=draftEssayID)
            self.draftEssay._load()
            self.essayRevisionContent=self.constructEssayScaffodling()
            self.smartNotes=self.constructSmartNotes()
            return jsonify(jsons.dump(self))
        except Exception as e:
            return str(e),500


    def _save(self,draftEssayID,currentEssayRevisionContent,currentNoteContent):
        try:
            currentEssayRevisionContent=json.loads(currentEssayRevisionContent)
            currentNoteContent=json.loads(currentNoteContent)
            return Response(status=204)
        except Exception as e:
            return str(e),500
    
    def constructSmartNotes(self):
        draftEssayID=self.draftEssay.essayID

        sampleNoteContent=[{'sectionID': '6', 'subtitle': 'header sample 6', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'sample question is this a question?', 'answer': 'yessss it is!', 'response': 'obviously!'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '7', 'subtitle': 'header sample 7', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '8', 'subtitle': 'header sample 8', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '9', 'subtitle': 'header sample 9', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}, {'sectionID': '10', 'subtitle': 'header sample 10', 'noteSectionContent': {'AINotes': [{'id': '0', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '1', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}, {'id': '2', 'content': {'question': 'content', 'answer': 'content', 'response': 'content'}, 'checked': False}], 'freeNotes': [{'id': '0', 'content': 'content', 'checked': False}, {'id': '1', 'content': 'content', 'checked': False}, {'id': '2', 'content': 'content', 'checked': False}, {'id': '3', 'content': 'content', 'checked': False}, {'id': '4', 'content': 'content', 'checked': False}, {'id': '5', 'content': 'content', 'checked': False}]}}]

        #query the database

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"SELECT noteSectionID,noteSectionName FROM `smartnotesection` WHERE noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        self.mysql.connection.commit()
        noteSections=cur.fetchall()
        noteSections=fetchToDict(cur,noteSections,outputMany=True)


        cur.close()

        smartNotes=[]
        for noteSection in noteSections:
            noteSectionDict={}
            noteSectionDict["sectionID"]=noteSections["noteSectionID"]
            noteSectionDict["subtitle"]=noteSections["noteSectionName"]
            noteSectionDict["noteSectionContent"]={}
            noteSectionDict["noteSectionContent"]["AINotes"]=[]
            noteSectionDict["noteSectionContent"]["freeNotes"]=[]

            
            smartNotes.append(noteSectionDict)

        smartNotes=sampleNoteContent

        return smartNotes
    
    def constructEssayScaffodling(self):
        draftEssayID=self.draftEssay.essayID

        sampleEssayRevisionContent=[{'sectionID': '6', 'subtitle': 'sample scaffolding header 6', 'paragraph': None}, {'sectionID': '7', 'subtitle': 'sample scaffolding header 7', 'paragraph': None}, {'sectionID': '8', 'subtitle': 'sample scaffolding header 8', 'paragraph': None}, {'sectionID': '9', 'subtitle': 'sample scaffolding header 9', 'paragraph':None}, {'sectionID': '10', 'subtitle': 'sample scaffolding header 10', 'paragraph': None}]

        #query the database

        cur=current_app.config["database"].connection.cursor()
        cur.execute(f"SELECT noteSectionID,noteSectionName FROM `smartnotesection` WHERE noteID=(SELECT noteID from smartnote where essayID=%s)",(draftEssayID,))
        self.mysql.connection.commit()
        scaffoldings=cur.fetchall()
        scaffoldings=fetchToDict(cur,scaffoldings,outputMany=True)
        cur.close()

        essayRevisionContent=[]
        for scaffolding in scaffoldings:
            scaffoldingContent={}
            scaffoldingContent["sectionID"]=scaffolding["noteSectionID"]
            scaffoldingContent["subtitle"]=scaffolding["noteSectionName"]
            scaffoldingContent["paragraph"]=None
            essayRevisionContent.append(scaffoldingContent)

        # essayRevisionContent=sampleEssayRevisionContent
        return essayRevisionContent
#this script should only be run on debug mode and localhosted system
import requests
from cmFunction import configFile


def loadEssayForConceptMap(essayID):
    url = 'http://localhost:5000/conceptMapInteractionAI/load'  # Adjust the URL to match your Flask app's URL
    data = {'essayID': essayID}  # Replace 'your_essay_id' with the actual essay ID you want to send

    try:
        response = requests.post(url, data=data)
        if response.status_code == 200:
            print(f'essayID {essayID} loaded')
        else:
            print('Failed:', response.status_code, response.text)
    except Exception as e:
        print('Error:', e)

def generateExpertEssay():
    url = '/ConceptMapInteractionAI/loadExpertEssay'  # Adjust the URL to match your Flask app's URL
    try:
        response = requests.get(url)
        if response.status_code == 204:
            print(f'expert essay generated')
        else:
            print('Failed:', response.status_code, response.text)
    except Exception as e:
        print('Error:', e)

def generateCM():
    url = '/ConceptMapInteractionAI/loadConceptMap'  # Adjust the URL to match your Flask app's URL
    try:
        response = requests.get(url)
        if response.status_code == 200:
            print(f'concept map generated')
        else:
            print('Failed:', response.status_code, response.text)
    except Exception as e:
        print('Error:', e)

def generateECM():
    pass

def generateSmartNotes():
    pass
#TODO:
#query essays that have been finalized, but don't have expert essay, concept map, and expert concept map
#query the user and userkeys
#structure the data [{"userkey":userkey,"essayID":essayID,"haveExpertEssay":false,"haveCM":false,"haveECM":false}]
#do the generate functions for false
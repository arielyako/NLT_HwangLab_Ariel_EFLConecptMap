appInfo={
    "appName":"Ligmap",
    "appVersion":"beta.1.0.11"
}

flaskAppConfig={"secretKey":"","dbReActivationPin":""}

#database configurations
databaseConfiguration={
"dbHost":'',
'dbUser':'',
'password':'',
'database':''
}

#models:
#OpenAI:
#gpt-4o-mini
#gpt-4o
#nvida:
#meta/llama-3.1-405b-instruct
#meta/llama3-70b-instruct

LLMConfig_depo={
    "openAI":{
        "APIKey":"",
        "baseURL":"https://api.openai.com/v1",
        "model":"gpt-4o"
    },
    "nvidia":{
        "APIKey":"",
        "baseURL":"https://integrate.api.nvidia.com/v1",
        "model":"meta/llama-3.1-405b-instruct"
    }
}

#to change the API service, change the key in this
LLMConfig=LLMConfig_depo["openAI"]

fileStorageConfig={
    "rootFolder":"",
    "photoStorage":"",
    "logFiles":""
}

experimentalConfig={
    "minPhoto":3,
    "topics":{
        1:{
            "topicName":"School culinary adventure",
            "scaffoldingForCG":["introduction","The shop / menu 1","the food / menu 2","the taste / menu 3", "other information / menu 4-n","conclusion"]
        },
        2:{
            "topicName":"Indonesia Independence Day Celebration",
            "scaffoldingForCG":["introduction","participants and locations","the activities","celebration outcome","conclusion"]
        },
        3:{
            "topicName":"Passion and Hobbies",
            "scaffoldingForCG":["introduction","how to do it?","why do you enjoy it?","where can you enjoy it?","conclusion"]
        }
    },
    "currentTopic":2,
    "topRecommendationLimit":7,
    "learningActivities":[
        {"title":"My Album",
         "url":"/albumCompose/browse",
         "icon":"bi-journal-album",
         "explanation":"In this activity, students will capture and compile photos from their environment, creating a visual album that reflects their unique perspective.",
         "participants":["EG","CG1"]},
        {"title":"Write Draft",
         "url":"/writingActivity1/browse",
         "icon":"bi-journal-richtext",
         "explanation":"Using the photo album as inspiration, students will draft an essay. This exercise encourages them to translate visual experiences into written narratives.",
         "participants":["EG","CG1"]},
        {"title":"Concept Map",
         "url":"/conceptMapInteractionAI/browse",
         "icon":"bi-diagram-3",
         "explanation":"Students will then engage with AI-powered concept mapping tools. This interaction will help them understand complex ideas and incorporate them into their essays.",
         "participants":["EG"]},
        {"title":"Essay Writing",
         "url":"/essayRevision/browse",
         "icon":"bi-layout-text-window-reverse",
         "explanation":"Finally, students will revise their initial drafts based on insights gained from the AI interaction. This step ensures their essays are not only creative but also intellectually robust.",
         "participants":["EG","CG1"]}
    ],
    "preTestTimeLimit":20*60,
    "postTestTimeLimit":20*60,
    "preTestOpen":True,
    "postTestOpen":False,
     "tools":[
        {"name":"help","url":"/help","bs-icon":"bi bi-question-circle"},
        {"name":"Google Translate","url":"https://translate.google.com/","bs-icon":"bi bi-translate"},
        {"name":"Youtube, for music","url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ","bs-icon":"bi bi-youtube"},
        {"name":"Basic Grammars","url":"https://www.talkenglish.com/grammar/grammar.aspx","bs-icon":"bi bi-question-circle"},
        {"name":"Google Classroom","url":"https://classroom.google.com/c/NzEwMjc5Mjg0NjUx?cjc=tvo2zvd","bs-icon":"bi bi-google"}
    ],
    "scoringRubric":{"fullName":["taskAchievement","coherenceCohesion","lexicalResource","grammar","overall"],"abbreviation":['T.A','C.C.','L.R.','gra.']}
}

visualConfig={
    "imagePlaceholder":"https://truth.bahamut.com.tw/s01/202307/38606692a20c0dc5611e9fa7d1cf7ce3.JPG"
}
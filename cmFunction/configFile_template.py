flaskAppConfig={"secretKey":""}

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
    "photoStorage":""
}

experimentalConfig={
    "minPhoto":3,
    "topics":{
        1:{
            "topicName":"favorite restaurant around school",
            "scaffoldingForCG":["introduction","","","","conclusion"]
        },
        2:{
            "topicName":"Indonesia Independence Day Celebration",
            "scaffoldingForCG":["introduction","","","","conclusion"]
        },
        3:{
            "topicName":"free topic",
            "scaffoldingForCG":["introduction","","","","conclusion"]
        }
    
    },
    "currentTopic":2,
    "topRecommendationLimit":7
}

visualConfig={
    "imagePlaceholder":"https://w.wallha.com/ws/14/J29NK3F6.png"
}
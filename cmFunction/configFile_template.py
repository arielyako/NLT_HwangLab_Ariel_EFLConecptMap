flaskAppConfig={"secretKey":""}

#database configurations
databaseConfiguration={
"dbHost":'',
'dbUser':'',
'password':'',
'database':''
}

LLMConfig_depo={
    "openAI":{
        "APIKey":"",
        "baseURL":"https://api.openai.com/v1",
        "model":"gpt-4o"
    },
    "nvidia":{
        "APIKey":"",
        "baseURL":"https://integrate.api.nvidia.com/v1",
        "model":"meta/llama3-70b-instruct"
    }
}

LLMConfig=LLMConfig_depo["nvidia"]

fileStorageConfig={
    "rootFolder":"",
    "photoStorage":""
}

experimentalConfig={
    "minPhoto":3,
    "topics":{
        1:{
            "topicName":"favorite restaurant around school"
        },
        2:{
            "topicName":"Indonesia Independence Day Celebration"
        },
        3:{}
    
    },
    "currentTopic":1,
    "topRecommendationLimit":3
}

visualConfig={
    "imagePlaceholder":"https://w.wallha.com/ws/14/J29NK3F6.png"
}
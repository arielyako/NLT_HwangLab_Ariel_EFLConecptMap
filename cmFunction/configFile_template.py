flaskAppConfig={"secretKey":""}

#database configurations
databaseConfiguration={
"dbHost":'',
'dbUser':'',
'password':'',
'database':''
}

#openAI configuration
openAIConfig={
    "openAIKey":""
}

nvidiaConfig={
    # "nvidiaKey":"",
    "nvidiaKey":"",
    "baseURL":""
}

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
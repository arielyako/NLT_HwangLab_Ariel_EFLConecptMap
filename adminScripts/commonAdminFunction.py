from flask import jsonify,current_app
import json
from cmFunction.commonFunction import fetchToDict

def getIPWhitelist():
    IPWhitelist=["127.0.0.1"]
    return IPWhitelist

def apiKeyCheck(apiKey):
    return True if apiKey=="" else False

#TODO: THIS IS A TEMPORARY FUNCTION FOR NEXT WEEK. DO A PROPER SHIT TO MAKE THE CODE MORE SCALABLE AND READABLE
def getWritingStatus(userGroupFilter,topic):
    queryParams = []
    filterQuery=""

    if userGroupFilter is not None and userGroupFilter!="":
        userGroupFilter=json.loads(userGroupFilter)

        if len(userGroupFilter)==0:
            return jsonify({"studentStatus":[]})
        
        userGroupFilter=tuple(userGroupFilter)
        filterQuery=f" where userGroup in %s"
        queryParams.append(userGroupFilter)

    query=f"""select cmuser.username,(ifnull(wrk.workCount,0)+ifnull(fin.finCount,0)+ifnull(map.mapCount,0)) as allEssay,ifnull(wrk.workCount,0) as workCount, ifnull(fin.finCount,0) as finCount,ifnull(map.mapCount,0) as mapCount,  revisionWorkingCount, revisionFinishedCount from cmuser 

left join (select count(essayID) as workCount,username from cmessay where essayStatus='working' and essayTopic=@essayTopic group by username ) as wrk on cmuser.username=wrk.username
left join (select count(essayID) as finCount,username from cmessay where essayStatus='finalized' and essayTopic=@essayTopic group by username ) as fin on cmuser.username=fin.username
left join (select count(essayID) as mapCount,username from cmessay where essayStatus='mapped' and essayTopic=@essayTopic group by username ) as map on cmuser.username=map.username

left join(
SELECT 
    cmuser.username,
    IFNULL(essayRevTopic.essayRevisionCount, 0) AS revisionWorkingCount,
    IFNULL(essayFinishedTopic.essayFinishedCount, 0) AS revisionFinishedCount
FROM 
    cmuser
LEFT JOIN 
    (SELECT 
        username,
        COUNT(essayRevisionID) AS essayRevisionCount 
    FROM 
        (SELECT 
            cmessayrevision.username, 
            cmessayrevision.essayRevisionID, 
            draftTable.essayTopic, 
            cmessayrevision.essayStatus 
        FROM 
            cmessayrevision
        LEFT JOIN 
            cmessay AS draftTable 
        ON 
            cmessayrevision.draftEssayID = draftTable.essayID) AS innerQuery 
    WHERE 
        essayTopic = @essayTopic 
    GROUP BY 
        username) AS essayRevTopic 
ON 
    cmuser.username = essayRevTopic.username
LEFT JOIN 
    (SELECT 
        username,
        COUNT(essayRevisionID) AS essayFinishedCount 
    FROM 
        (SELECT 
            cmessayrevision.username, 
            cmessayrevision.essayRevisionID, 
            draftTable.essayTopic, 
            cmessayrevision.essayStatus 
        FROM 
            cmessayrevision
        LEFT JOIN 
            cmessay AS draftTable 
        ON 
            cmessayrevision.draftEssayID = draftTable.essayID) AS innerQuery 
    WHERE 
        essayTopic = @essayTopic 
        AND essayStatus = 'revision_finalized' 
    GROUP BY 
        username) AS essayFinishedTopic 
ON 
    cmuser.username = essayFinishedTopic.username
WHERE 
    cmuser.userType = 'EG'

UNION ALL

SELECT 
    cmuser.username,
    IFNULL(essayRevTopic.essayRevisionCount, 0) AS revisionWorkingCount,
    IFNULL(essayFinishedTopic.essayFinishedCount, 0) AS revisionFinishedCount
FROM 
    cmuser
LEFT JOIN 
    (SELECT 
        username,
        COUNT(essayRevisionID) AS essayRevisionCount 
    FROM 
        (SELECT 
            cmessayrevision_cg1.username, 
            cmessayrevision_cg1.essayRevisionID, 
            draftTable.essayTopic, 
            cmessayrevision_cg1.essayStatus 
        FROM 
            cmessayrevision_cg1
        LEFT JOIN 
            cmessay AS draftTable 
        ON 
            cmessayrevision_cg1.draftEssayID = draftTable.essayID) AS innerQuery 
    WHERE 
        essayTopic = @essayTopic 
    GROUP BY 
        username) AS essayRevTopic 
ON 
    cmuser.username = essayRevTopic.username
LEFT JOIN 
    (SELECT 
        username,
        COUNT(essayRevisionID) AS essayFinishedCount 
    FROM 
        (SELECT 
            cmessayrevision_cg1.username, 
            cmessayrevision_cg1.essayRevisionID, 
            draftTable.essayTopic, 
            cmessayrevision_cg1.essayStatus 
        FROM 
            cmessayrevision_cg1
        LEFT JOIN 
            cmessay AS draftTable 
        ON 
            cmessayrevision_cg1.draftEssayID = draftTable.essayID) AS innerQuery 
    WHERE 
        essayTopic = @essayTopic 
        AND essayStatus = 'revision_finalized' 
    GROUP BY 
        username) AS essayFinishedTopic 
ON 
    cmuser.username = essayFinishedTopic.username
WHERE 
    cmuser.userType = 'CG1'
) as revTable on cmuser.username=revTable.username
{filterQuery}
order by username
   """
    cur=current_app.config['database'].connection.cursor()
    cur.execute(f"SET @essayTopic = %s",(topic,))
    cur.execute(query,queryParams)
    studentWritingStatus=cur.fetchall()

    studentWritingStatus=fetchToDict(cur,studentWritingStatus,outputMany=True)
    cur.close()
    

    return jsonify({"studentWritingStatus":studentWritingStatus})
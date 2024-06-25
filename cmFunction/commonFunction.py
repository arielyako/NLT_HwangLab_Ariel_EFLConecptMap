import datetime
from cmFunction import configFile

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
        if len(container)==1:
            container=container[0]
        elif len(container)==0:
            return None
    return container


def showDIV(content):
    if content is not None:
        content = content.replace("\n", "<div>", 1).replace("\n", "</div><div>")
        if "\n" in content: # check if there are any newlines left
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

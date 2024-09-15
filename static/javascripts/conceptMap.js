function loadConceptMap(){
    return new Promise((resolve,reject)=>{
        $.ajax({
            url:window.location.pathname+"/loadConceptMap",
            method:"GET",
            success:function(response){
                document.getElementById("mapPlaceholder1").remove();
                var conceptMap=JSON.parse(response["conceptMap"]);
                treeGraphing("#mapContainer", conceptMap,expert=false);
                resolve();
            },
            error:function(){
                document.getElementById("mapPlaceholder1").innerHTML="failed to load map, please contact the teacher";
                reject();
            }
        });
    });
}

function loadExpertConceptMap(){
    return new Promise((resolve,reject)=>{
        $.ajax({
            url:window.location.pathname+"/loadExpertConceptMap",
            method:"GET",
            success:function(response){
                document.getElementById("mapPlaceholder2").remove();
                var expertConceptMap=JSON.parse(response["expertConceptMap"]);
                treeGraphing("#mapContainer2", expertConceptMap,expert=true,mapID=response["expertConceptMapID"]);
                resolve();
            },
            error:function(jqXHR){
                document.getElementById("mapPlaceholder2").innerHTML="failed to load map, please contact the teacher. "+jqXHR.responseText;
                reject();
            }
        });
    });
}
function loadConceptMap(){
    $.ajax({
        url:"/ConceptMapInteractionAI/loadConceptMap",
        method:"GET",
        success:function(response){
            document.getElementById("mapPlaceholder1").remove();
            var conceptMap=JSON.parse(response["conceptMap"]);
            treeGraphing("#mapContainer", conceptMap,expert=false)
        },
        error:function(){
            document.getElementById("mapPlaceholder1").innerHTML="failed to load map, please contact the teacher"
        }
    });
}

function loadExpertConceptMap(){
    return new Promise((resolve, reject) => {
        $.ajax({
            url:"/ConceptMapInteractionAI/loadExpertConceptMap",
            method:"GET",
            success:function(response){
                document.getElementById("mapPlaceholder2").remove();
                var expertConceptMap=JSON.parse(response["expertConceptMap"]);
                treeGraphing("#mapContainer2", expertConceptMap)
                resolve();
            },
            error:function(){
                document.getElementById("mapPlaceholder2").innerHTML="failed to load map, please contact the teacher"
                reject();
            }
        });
    })
}
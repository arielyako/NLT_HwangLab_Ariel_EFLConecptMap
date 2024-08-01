function loadExpertEssay(){
    return $.ajax({
        url:"/ConceptMapInteractionAI/loadExpertEssay",
        method:"GET",
        success:function(){

        },
        error:function(jqXHR){
            notify("failed to load. Message: "+jqXHR.responseText);
        }
    })
}

function loadEssay(){
    $.ajax({
        url:"/conceptMapInteractionAI/loadEssay",
        method:"GET",
        success:function(response){
            let essayPane=document.getElementById("essayPane");
            essayTitle=response["essayTitle"];
            essayContent=response["essayContent"];
            essayCover=response["essayCover"];
            console.log(essayContent)
            essayPane.innerHTML=essayContent
            
        }
    });
}
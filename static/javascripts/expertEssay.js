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
            // let essayPane=document.getElementById("essayPane");
            let draftEssayTitle=response["essayTitle"];
            let draftEssayContent=response["essayContent"];
            let essayCover=response["essayCover"];
            // console.log(essayContent)
            // essayPane.innerHTML=essayContent

            let draftEssayContainer=document.getElementById("essayPane");

            draftEssayContainer.innerHTML="";

            draftEssayContent=draftEssayContent.split("\n");

            let titleContainer=document.createElement("h3");
            titleContainer.innerText=draftEssayTitle;
            draftEssayContainer.appendChild(titleContainer);

            draftEssayContent.forEach(function(paragraph){
                if(paragraph!==null&&paragraph.trim()!==""){
                    let p=document.createElement("p");
                    p.innerText=paragraph;
                    draftEssayContainer.appendChild(p.cloneNode(true));
                }
            })
            draftEssayContainer.appendChild(document.createElement("br"));
            
        }
    });
}
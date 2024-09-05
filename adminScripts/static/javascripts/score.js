

function getScoringRubric(callback){
    let scoringRubric;
    $.ajax({
        url:"/teacher/getScoringRubric?rubricType=manual",
        type:"GET",
        success:function(response){
            callback(response);
        }
    });
}

function submitEssayScore(requestURL,getCurrentActiveFunction,scoringRubric,scoreFields,submitButton,gradeButton){
    // getScoringRubric(function(scoringRubric){
    //     let scoreFields={};
    //     for(let rubric of scoringRubric){
    //         scoreFields[rubric]=document.getElementById(rubric)
    //     }
        
        submitButton.addEventListener("click",function(){
            console.log("sub");
            let submitButtonInner=submitButton.innerHTML;
            submitButton.innerHTML=`<div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div>`;
            submitButton.disabled=true;
            let activeID=getCurrentActiveFunction();
            let scores={}

            for(let rubric of scoringRubric){
                scores[rubric]=scoreFields[rubric].value;
                if(scores[rubric]==null){
                    scores[rubric]=0;
                }
            }

            $.ajax({
                url:requestURL,
                type:"POST",
                data:{"activeID":activeID,"scores":JSON.stringify(scores)},
                success:function(scores){
                    console.log(submitButtonInner);
                    submitButton.innerHTML=submitButtonInner;
                    submitButton.disabled=false;
                    gradeButton.style.cursor="pointer";
                    gradeButton.className="text-primary";
                    gradeButton.textContent=scores["overall"];
                }

            });
        });
    // });
}
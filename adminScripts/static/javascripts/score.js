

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
        // let scoringModal = new bootstrap.Modal(document.getElementById('scoringModal'));
        // console.log(scoringModal);

        submitButton.addEventListener("click",function(){
            console.log("sub");
            let submitButtonInner=submitButton.innerHTML;
            submitButton.innerHTML=`<div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div>`;
            submitButton.disabled=true;
            let activeID=getCurrentActiveFunction();
            let scores={}

            for(let rubric of scoringRubric){
                scores[rubric]=scoreFields[rubric].value;
                if(scores[rubric]==null||scores[rubric]==""){
                    scores[rubric]=0;
                }
            }

            $.ajax({
                url:requestURL,
                type:"POST",
                data:{"activeID":activeID,"scores":JSON.stringify(scores)},
                success:function(scores){                    
                    gradeButton.style.cursor="pointer";
                    gradeButton.className="text-primary";
                    gradeButton.textContent=scores["overall"];
                    notify("score submitted","bg-success text-white");
                    
                    $("#scoringModal").modal("hide");
                },
                error:function(){

                },
                complete:function(){
                    submitButton.innerHTML=submitButtonInner;
                    submitButton.disabled=false;
                }

            });
        });
    // });
}
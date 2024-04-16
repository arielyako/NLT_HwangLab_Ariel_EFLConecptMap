function guidedInteractionBoxTemplate(guidedInteractionID,guidedInteractionInner){
    return `
    <div class="border rounded p-2 py-4 shadow-sm my-4 border-opacity-50" id="guidedInteractionBox-${guidedInteractionID}" guidedInteractionID="${guidedInteractionID}">
        ${guidedInteractionInner}
    </div>
        `;
};

function guidedInteractionInnerTemplate(guidedInteractionID,guidedInteractionQuestion,guidedInteractionAnswer){
    return `
        <label for="guidedInteractionAnswer-${guidedInteractionID}" class="form-label">${guidedInteractionQuestion}</label>
        <textarea class="form-control" id="guidedInteractionAnswer-${guidedInteractionID}" rows="3" placeholder="answer here">${guidedInteractionAnswer}</textarea>
        <div class="d-flex justify-content-end mt-2 d-none" id="guidedInteractionSubmitAnswerContainer-${guidedInteractionID}">
            <button class="btn btn-sm btn-primary" id="guidedInteractionSubmitAnswer-${guidedInteractionID}">save</button>
        </div>
    `;
}

function editingInterface(){
    //let guidedInteractionAnswers = document.querySelectorAll('[id*="guidedInteractionAnswer"]');
    let guidedInteractionIDs = Array.from(document.querySelectorAll('[guidedInteractionID]')).map(el => el.getAttribute('guidedInteractionID'));
    
    guidedInteractionIDs.forEach((guidedInteractionID) => {
        document.getElementById("guidedInteractionAnswer-"+guidedInteractionID).addEventListener("click",function(event){
            let buttonContainer=document.getElementById("guidedInteractionSubmitAnswerContainer-"+guidedInteractionID);
            buttonContainer.classList.remove("d-none");
            saveGuidedInteractionAnswer(guidedInteractionID);
        });
    });

}

function saveGuidedInteractionAnswer(guidedInteractionID){
    let guidedInteractionSubmitAnswer=document.getElementById("guidedInteractionSubmitAnswer-"+guidedInteractionID);
    let guidedInteractionSubmitAnswerContainer=document.getElementById("guidedInteractionSubmitAnswerContainer-"+guidedInteractionID);

    guidedInteractionSubmitAnswer.addEventListener("click",function(){
        guidedInteractionSubmitAnswer.innerHTML='<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>';
        guidedInteractionSubmitAnswer.disabled=true;
        let guidedInteractionAnswer=document.getElementById("guidedInteractionAnswer-"+guidedInteractionID).value;
        //set ajax request here
        $.ajax({
            url:"/ConceptMapInteractionAI/saveGuidedInteractionAnswer",
            type:"POST",
            data:{
                "guidedInteractionID":guidedInteractionID,
                "guidedInteractionAnswer":guidedInteractionAnswer,},
            success: function(){
                guidedInteractionSubmitAnswerContainer.classList.add("d-none");
            },
            error:function(){
                console.log("eee")
            },
            complete:function(){
                guidedInteractionSubmitAnswer.disabled=false;
                guidedInteractionSubmitAnswer.innerHTML="save";
            }
        });
    });
}

function newGuidedInteraction(){
    let newGuidedInteractionButton=document.getElementById('newGuidedInteraction');
    newGuidedInteractionButton.addEventListener('click', function() {
        newGuidedInteractionButton.style.pointerEvents='none';

        var loading=`<div class="d-flex justify-content-center my-5"><div class="spinner-border spinner-border-sm" role="status" style="width: 30px; height: 30px;"><span class="visually-hidden">Loading...</span></div></div>`

        // document.getElementById('guidedInteractionContainer').innerHTML += html;

        document.getElementById("newGuidedInteraction").insertAdjacentHTML('beforebegin', guidedInteractionBoxTemplate("temporary",loading));

        let guidedInteractionBox=document.getElementById("guidedInteractionBox-temporary");

        $.ajax({
            url:"/ConceptMapInteractionAI/newGuidedInteraction",
            type:"GET",
            success: function(response){
                var guidedInteractionID = response["newID"]; // replace with your actual ID
                var guidedInteractionQuestion = response["newGuidedInteractionQuestion"]; // replace with your actual content
                console.log(guidedInteractionQuestion);

                // var html = `
                //     <label for="guidedInteractionAnswer-${guidedInteractionID}" class="form-label">${guidedInteractionContent}</label>
                //     <textarea class="form-control" id="guidedInteractionAnswer-${guidedInteractionID}" rows="3" placeholder="answer here"></textarea>
                //     <div class="d-flex justify-content-end mt-2 d-none" id="guidedInteractionSubmitAnswerContainer-${guidedInteractionID}">
                //         <button class="btn btn-sm btn-primary" id="guidedInteractionSubmitAnswer-${guidedInteractionID}">save</button>
                //     </div>`;
                

                // guidedInteractionBox.innerHTML = html;
                // guidedInteractionBox.setAttribute("guidedInteractionID",guidedInteractionID)
                // guidedInteractionBox.id="guidedInteractionBox-"+guidedInteractionID
                // editingInterface();
                guidedInteractionBox.innerHTML=guidedInteractionInnerTemplate(guidedInteractionID,guidedInteractionQuestion,"");
                guidedInteractionBox.setAttribute("guidedInteractionID",guidedInteractionID)
                guidedInteractionBox.id="guidedInteractionBox-"+guidedInteractionID;

                editingInterface();

                newGuidedInteractionButton.style.pointerEvents = 'auto';
            },
            error:function(){
                guidedInteractionBox.remove();
                alert("generation error: please contact the teacher");
            },
        });
        
    });

}

function loadGuidedInteraction(){
    $.ajax({
        url:"/ConceptMapInteractionAI/loadGuidedInteraction",
        type:"GET",
        success: function(response){
            response["guidedInteractions"].forEach((guidedInteraction)=>{
                //get the datas
                var guidedInteractionID = guidedInteraction["guidedInteractionID"];
                var guidedInteractionQuestion = guidedInteraction["question"];
                var guidedInteractionAnswer = guidedInteraction["answer"];
                if(guidedInteractionAnswer==null){
                    guidedInteractionAnswer="";
                }

                //make a container
                document.getElementById("newGuidedInteraction").insertAdjacentHTML('beforebegin', guidedInteractionBoxTemplate(guidedInteractionID,guidedInteractionInnerTemplate(guidedInteractionID,guidedInteractionQuestion,guidedInteractionAnswer)));
            });
            document.getElementById("guidedInteractionPlaceholder").remove();
            document.getElementById("guidedInteractionContainer").classList.remove("d-none");
            editingInterface();
        }
    })
}
function createAINote(question){
    let questionID=question["questionID"];
    let interactionContainer=document.createElement("div");
    interactionContainer.className="p-3 rounded-4 mb-2 bg-body glow-border bg-highliter shadow";

    let questionSpan=document.createElement("span");
    
    questionSpan.innerText="Question";

    let answerSpan=document.createElement("span");
    answerSpan.innerText="Answer";

    let responseSpan=document.createElement("span");
    responseSpan.innerText="Response";

    questionSpan.className=responseSpan.className=answerSpan.className="text-secondary fw-lighter user-select-none";

    let questionP=document.createElement("p");
    questionP.className="user-select-none";
    questionP.innerText=question["question"];

    interactionContainer.appendChild(questionSpan);
    interactionContainer.appendChild(questionP);

    //create the textarea
    let textButtonContainer=document.createElement("div");
    textButtonContainer.className="d-flex align-items-end mb-3"
    let textArea=document.createElement("div");
    textArea.contentEditable="plaintext-only"
    textArea.setAttribute("placeholder","write your answer here...");
    textArea.className= "form-control mt-2";
    textArea.innerText=question["answer"];
    let currentAnswer=question["answer"]; //register the stored answer
    
    let sendButton=document.createElement("button");
    sendButton.className="btn btn-primary rounded-pill ms-2";
    sendButton.innerHTML=`<i class="bi bi-send-fill"></i>`;
    sendButton.disabled=true;

    let response=document.createElement("div"); response.className="mx-2 my-2 rounded-4 border-success";

    let responseP=document.createElement("p");


    textArea.addEventListener("input",function(){
        if(textArea.innerText.trim()!==currentAnswer&textArea.innerText.trim() !== ""){
            sendButton.disabled=false;
        }
        else{
            sendButton.disabled=true;
        }
    });

    textArea.addEventListener('keydown', function(event) {
        if (event.key === 'Enter'&&!event.shiftKey) {
            event.preventDefault(); // prevent the default action (new line)
            sendAINoteAnswer(textArea, currentAnswer,questionID, interactionContainer, responseSpan,responseP, sendButton).then(function(result) {
                currentAnswer = result;
            });
        }
    });

    sendButton.addEventListener("click", function() {
        sendAINoteAnswer(textArea, currentAnswer,questionID, interactionContainer, responseSpan,responseP, sendButton).then(function(result) {
            currentAnswer = result;
        }); 
    });
    
    interactionContainer.appendChild(answerSpan);
    textButtonContainer.appendChild(textArea);
    textButtonContainer.appendChild(sendButton);
    interactionContainer.appendChild(textButtonContainer);
    // interactionContainer.appendChild(response);
    if(question["response"]!==null&&question["response"].trim()!==""){
        interactionContainer.appendChild(responseSpan);
        responseP.innerText=question["response"];
        interactionContainer.appendChild(responseP)
    }
    return interactionContainer
}

function addList(placeholderLi=false,listContent=null){
    var li=document.createElement("li");
    li.setAttribute("contenteditable",true);
    li.className="freeNoteItem mb-2"

    if(placeholderLi==true){
        li.setAttribute("placeholder","what concept you want to include? what do you want to explain about that?")
    }

    li.textContent=listContent;
    // li.addEventListener("keydown",function(e){
    //     if(e.key==="Enter"){
    //         e.preventDefault();
    //         let nextP=addParagraph(placeholderP=false,paragraphContent=null);
    //         li.parentElement.appendChild(nextP);
    //         nextP.focus();
    //     }
    // });

    return li
}

function createFreeNote(idx,sectionID,value){
    let freeNoteContainer=document.createElement("div");
    freeNoteContainer.className="pt-3 pb-1 mb-3 rounded-4 text-break d-flex flex-column glow-border p-2 shadow bg-highliter";


    let editableDiv = document.createElement("div");
    editableDiv.className="mb-3 ps-2";
    editableDiv.style="min-height:100px; outline:0px solid transparent;";
    editableDiv.contentEditable = "plaintext-only";
    editableDiv.id="noteContent"+idx;
    
    if(value){
        value.forEach(item=>{
            editableDiv.appendChild(addList(false,item));
        })
    }

    editableDiv.appendChild(addList(true,null));


    let sendButton=document.createElement("button");
    sendButton.className="btn btn-primary rounded-pill ms-auto me-2 mb-1";
    sendButton.innerHTML=`<i class="bi bi-floppy-fill"></i> save`;

    sendButton.addEventListener("click",function(){
        let freeNoteContent=editableDiv.children;
        sendFreeNote(sectionID,freeNoteContent,sendButton);
    })

    editableDiv.addEventListener("focusout",function(){
        let freeNoteContent=editableDiv.children;
        console.log(freeNoteContent);
        if(freeNoteContent[freeNoteContent.length-1].innerText!==null&&freeNoteContent[freeNoteContent.length-1].innerText.trim()!==""){
            editableDiv.appendChild(addList(true,null));
        }
    });

    //text only paste
    // editableDiv.addEventListener("paste", function(e) {
    //     // cancel paste
    //     e.preventDefault();
    //     // get text representation of clipboard
    //     var text = (e.originalEvent || e).clipboardData.getData('text/plain');
    //     // insert text manually
    //     document.execCommand("insertHTML", false, text);
    // });

    // let observer = new MutationObserver(function(mutations) {
    //     mutations.forEach(function(mutation) {
    //         if (!editableDiv.hasChildNodes()) {
    //             editableDiv.appendChild(document.createElement("li"));
    //         }
    //     });
    // });

    // observer.observe(editableDiv, { childList: true });

    freeNoteContainer.appendChild(editableDiv);
    freeNoteContainer.appendChild(sendButton);

    return freeNoteContainer;
}

function sendAINoteAnswer(textArea,currentAnswer,questionID,interactionContainer, responseSpan,responseP,sendButton){
    let answer=textArea.innerText.trim()
    if(answer!== ""&answer!==currentAnswer){
        
        if(responseSpan.parentNode==interactionContainer){
            interactionContainer.removeChild(responseSpan);
        }
        if(responseP.parentNode==interactionContainer){
            interactionContainer.removeChild(responseP);
        }

        let responseLoading=document.createElement("div");
        responseLoading.className="d-flex align-items-center justify-content-center";
        responseLoading.innerHTML=`<div class="spinner-border" role="status"><span class="visually-hidden">Loading...</span></div>`;
        interactionContainer.appendChild(responseLoading);


        sendButton.disabled=true;
        textArea.contentEditable=false;
        return new Promise((resolve, reject) => {$.ajax({
            url:"/smartNote/submitAIAnswer",
            method:"post",
            data:{"answer":answer,"questionID":questionID},
            success:function(reply){
                responseLoading.remove();
                interactionContainer.appendChild(responseSpan);
                responseP.innerText=reply["response"];
                interactionContainer.appendChild(responseP);
                textArea.contentEditable="plaintext-only";
                resolve(answer); //update the stored answer to the current answer
            },
            error:function(){
                notify("answer failed to be recorded",background="bg-danger text-white");
                response.innerHTML="";
                sendButton.disabled=false;
                textArea.contentEditable="plaintext-only";
                resolve(currentAnswer); //do not update the stored answer
            }
        })
        });
    }
    else if(answer==currentAnswer){
        notify("don't send the same answer",background="bg-warning text-dark");
        return Promise.resolve(currentAnswer);
    }
    else{
        notify("fill the answer first",background="bg-warning text-dark");
        return Promise.resolve(currentAnswer);
    }
    
}

function sendFreeNote(sectionID,freeNoteContent,sendButton){
    sendButton.disabled=true;
    sendButton.innerHTML=`<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>`;
    var freeNoteContentText=[];
    for(let listItem of freeNoteContent){
        if(listItem!==null&&listItem.innerText.trim()!==""){
            freeNoteContentText.push(listItem.innerText);
        }
    }
    freeNoteContentText=JSON.stringify(freeNoteContentText);
    $.ajax({
        url:"/smartNote/saveFreenote",
        method:"post",
        data:{"sectionID":sectionID,"freeNoteContent":freeNoteContentText},
        success:function(){
            notify("saved!")
            
        },
        error:function(jqXHR){   
            notify("error: "+jqXHR.responseText+". Please contact the teacher about this");
        },
        complete:function(){
            sendButton.disabled=false;
            sendButton.innerHTML=`<i class="bi bi-floppy-fill"></i> save`;
        }

    });
}

function loadNote(){
    $.ajax({
        url:"/ConceptMapInteractionAI/loadNote",
        method:"GET",
        success:function(response){
            let note = JSON.parse(response);
            // let entries = Object.entries(obj);
            // let note = new Map(entries);
            let container = document.getElementById("freeNoteContainer_note");
            container.innerHTML=""
            // Create a new div element for the accordion
            let accordion = document.createElement("div");
            accordion.className = "accordion rounded-4";
            accordion.id = "smartNote";

            let idx=0;
            for(let sectionID in note){
                    // Create a new div for the accordion item
                    let accordionItem = document.createElement("div");
                    accordionItem.className = "accordion-item border-0";

                    // Create the accordion header
                    let accordionHeader = document.createElement("h2");
                    accordionHeader.className = "accordion-header";
                    accordionHeader.id = "heading" + idx;

                    // Create the button that will be used to expand and collapse the accordion item
                    let button = document.createElement("button");
                    button.className = "accordion-button collapsed fw-bold";
                    button.type = "button";
                    button.dataset.bsToggle = "collapse";
                    button.dataset.bsTarget = "#collapse" + idx;
                    button.setAttribute("aria-expanded", "false");
                    button.setAttribute("aria-controls", "collapse" + idx);
                    button.textContent = note[sectionID]["subtitle"];
                    
                    // Append the button to the accordion header
                    accordionHeader.appendChild(button);

                    // Create the accordion collapse div
                    let accordionCollapse = document.createElement("div");
                    accordionCollapse.id = "collapse" + idx;
                    accordionCollapse.className = "accordion-collapse collapse";
                    accordionCollapse.setAttribute("aria-labelledby", "heading" + idx);

                    // Create the accordion body
                    let accordionBody = document.createElement("div");
                    accordionBody.className = "accordion-body p-2";

                    let interactionAll=document.createElement("div")
                    let AIheader=document.createElement("div")
                    AIheader.className="d-flex align-items-center justify-content-center text-secondary mt-4";
                    let AIheaderText=document.createElement("span");
                    AIheaderText.className="fs-6 mb-1";
                    AIheaderText.innerHTML='<i class="bi bi-cpu-fill"></i> AI questions';
                    AIheader.appendChild(AIheaderText);

                    accordionBody.appendChild(AIheader);

                    //create the form
                    note[sectionID]["question"].forEach((question)=>{
                        let interactionContainer=createAINote(question)
                        accordionBody.appendChild(interactionContainer);
                    }
                    )

                    // Create the editable div inside the accordion body
                    let freeNoteHeader=document.createElement("div")
                    freeNoteHeader.className="d-flex align-items-center justify-content-center text-secondary mt-4";
                    let freeNoteHeaderText=document.createElement("span");
                    freeNoteHeaderText.className="fs-6 mb-1";
                    freeNoteHeaderText.innerHTML='<i class="bi bi-card-list"></i> free note';
                    freeNoteHeader.appendChild(freeNoteHeaderText);

                    // let editableadssDiv = document.createElement("ul");
                    // editableDiv.className = "p-3 border rounded-2 mb-5";
                    // editableDiv.style="min-height:100px;";
                    // editableDiv.contentEditable = "true";
                    // editableDiv.setAttribute("placeholder", "<li>Start to write your note here...</li>");
                    // editableDiv.id="noteContent"+idx;
                    // editableDiv.textContent=value;
                    // editableDiv.addEventListener("paste", function(e) {
                    //     // cancel paste
                    //     e.preventDefault();

                    //     // get text representation of clipboard
                    //     var text = (e.originalEvent || e).clipboardData.getData('text/plain');

                    //     // insert text manually
                    //     document.execCommand("insertHTML", false, text);
                    // });
                    // editableDiv.appendChild(document.createElement("li"))
                    editableDiv=createFreeNote(idx,sectionID,note[sectionID]["freeNote"]);
                    // Append the editable div to the accordion body
                    
                    accordionBody.appendChild(freeNoteHeader);
                    accordionBody.appendChild(editableDiv);

                    // Append the accordion body to the accordion collapse div
                    accordionCollapse.appendChild(accordionBody);
                    // Append the accordion header and accordion collapse div to the accordion item
                    accordionItem.appendChild(accordionHeader);
                    accordionItem.appendChild(accordionCollapse);
                    // Append the accordion item to the accordion
                    accordion.appendChild(accordionItem);
                    // Append the accordion to the container
                    container.appendChild(accordion);
                    idx++;
                }

            notify("note loaded");
        },
        error:function(jqXHR){
            failNote(jqXHR.responseText)
        }
    });
}

function failNote(message){
    let container = document.getElementById("freeNoteContainer_note");
    container.innerHTML=message;
    let noteButton=document.getElementById("notesButton");
    noteButton.disabled=true;

    notify(message,"bg-danger text-white");
}

            // Iterate over each header in the sampleHeader array
    
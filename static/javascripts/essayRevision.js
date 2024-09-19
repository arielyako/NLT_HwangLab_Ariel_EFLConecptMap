var selectedDraftID=null;
var workedEssayContent={};
var workedNoteContent={};
var workedNoteContentClones={};
var allowWrite=true;
var activeRevision;

var contentPlaceholders={
    "question":"there is no question available",
    "answer":"You have not answered this question before",
    "response":"There is no response received",
    "paragraph":"type the paragraph here..."
}

var haveUnsaved=false;

function createParagraphScaffolding(sectionID,subtitle,paragraphContent){
    let mainDiv = document.createElement('div');
    mainDiv.className = 'shadow-sm rounded-4 bg-highliter';

    // Create the scaffolding-header div
    let headerDiv = document.createElement('div');
    headerDiv.className = 'scaffolding-header rounded-4 rounded-bottom-0 p-1 ps-3 pt-3';

    // Create the h6 element
    let h6 = document.createElement('h6');
    h6.textContent = subtitle;
    h6.setAttribute("translate","no");

    // Append the h6 to the header div
    headerDiv.appendChild(h6);

    

    // Create the paragraph
    let paragraph = document.createElement('p');
    paragraph.className = 'essay-paragraph p-3';

    if(allowWrite){
        paragraph.contentEditable = 'plaintext-only';
        paragraph.setAttribute("placeholder",contentPlaceholders["paragraph"]);

        paragraph.addEventListener("focus",function(){
            // if (this.textContent === 'type the paragraph here...') { // If it's the placeholder
            //     this.textContent = ''; // Clear the placeholder
            //     this.style.removeProperty("color"); // Reset the color
            // }
            headerDiv.style.backgroundImage="linear-gradient(140deg, rgba(144, 243, 254, 0.432) 0%, rgba(154, 115, 181, 0.205) 44%, rgba(0,0,0,0) 100%)";
            if(workedNoteContent!==null&&Object.keys(workedNoteContent).length>0){
                renderNotes(sectionID);
            }
        });

        paragraph.addEventListener("blur",function(){
            // if (this.textContent === '') { // If nothing was entered
            //     this.textContent = 'type the paragraph here...'; // Reset the placeholder
            //     this.style.color = '#888'; // Reset the color
            // }
            headerDiv.style.backgroundImage="";
        });
    
        paragraph.addEventListener("input",function(){
            console.log("in");
            haveUnsaved=true;
            countWords();
        })
    
        paragraph.addEventListener("keydown",e=>{
            if(e.key=='Enter'){
                e.preventDefault();
    
            }
        });
    }
    else{
        paragraph.contentEditable=allowWrite;
        if(paragraphContent==""||paragraphContent==null){
            paragraph.innerText="the author is still working on this";
            paragraph.classList.add("text-secondary");
        }
        mainDiv.style.cursor="pointer";

        // mainDiv.addEventListener("click",function(){
        //     renderNotes(sectionID);
        // });
        
        mainDiv.addEventListener("click",function(){
            if(workedNoteContent!==null&&Object.keys(workedNoteContent).length>0){
                renderNotes(sectionID);
            }
        });
        
    }

    if(paragraphContent!==""&&paragraphContent!==null){
        paragraph.innerText=paragraphContent;
    }
    else{
        // paragraph.textContent = 'type the paragraph here...'; // Set initial placeholder text
        // paragraph.style.color = '#888'; // Set initial placeholder text color
    }

    // Append the header and paragraph to the main div
    mainDiv.appendChild(headerDiv);
    mainDiv.appendChild(paragraph);

    return mainDiv
}



function renderNotesHandler(noteContainer,workedNoteSection,workedNoteSectionClone){

    let subtitle=workedNoteSection["subtitle"];
    let AINoteHeader=workedNoteSection["content"]["AINoteHeader"];
    let FreeNoteHeader=workedNoteSection["content"]["FreeNoteHeader"];
    let AINotes=workedNoteSectionClone["AINotes"];
    let FreeNotes=workedNoteSectionClone["FreeNotes"];

    noteContainer.appendChild(subtitle.cloneNode(true));

    noteContainer.appendChild(AINoteHeader.cloneNode(true));

    // noteInputCloner(AINotes,"AINotes");
    for(let noteID in AINotes){
        noteContainer.appendChild(AINotes[noteID]);
    }
    if(Object.keys(FreeNotes).length>0){
        noteContainer.appendChild(FreeNoteHeader.cloneNode(true));

        // noteInputCloner(FreeNotes,"FreeNotes");
        for(let noteID in FreeNotes){
            noteContainer.appendChild(FreeNotes[noteID]);
        }
    }
}


function renderNotes(
    sectionID,
    containers=["note-pane","note-pane-mob"]
){

    var workedNoteSection=workedNoteContent[sectionID];
    var workedNoteSectionCloneDesktop=workedNoteContentClones["note-pane"][sectionID];
    var workedNoteSectionCloneMobile=workedNoteContentClones["note-pane-mob"][sectionID];

    var noteContainerDesktop=document.getElementById("note-pane");
    var noteContainerMobile=document.getElementById("note-pane-mob");

    noteContainerDesktop.innerHTML="";
    try{noteContainerMobile.innerHTML="";} catch{}
    
    renderNotesHandler(noteContainerDesktop,workedNoteSection,workedNoteSectionCloneDesktop);
    try{renderNotesHandler(noteContainerMobile,workedNoteSection,workedNoteSectionCloneMobile);} catch{}
}

function createAINoteLabel(){
    let label = document.createElement('label');
    let div1 = document.createElement('div');
    let input = document.createElement('input');
    let div2 = document.createElement('div');
    let span1 = document.createElement('span');
    let p1 = document.createElement('p');
    let span2 = document.createElement('span');
    let p2 = document.createElement('p');
    let span3 = document.createElement('span');
    let p3 = document.createElement('p');

    // Set attributes and content
    label.className = "p-3 shadow-sm rounded-4 d-flex mb-2 bg-highliter";
    input.type = "checkbox";
    input.checked=false;
    input.className = "form-check-input";
    div2.className = "ms-3";
    span1.className = span2.className = span3.className = "text-secondary fw-lighter ";
    span1.textContent = "Question";
    span2.textContent = "Answer";
    span3.textContent = "Response";
    p1.textContent = p2.textContent = p3.textContent = "content";

    // Append elements
    div1.appendChild(input);
    div2.appendChild(span1);
    div2.appendChild(p1);
    div2.appendChild(span2);
    div2.appendChild(p2);
    div2.appendChild(span3);
    div2.appendChild(p3);
    label.appendChild(div1);
    label.appendChild(div2);

    return label
}

function getContent(p,noteContent,contentType){
    if(noteContent[contentType]!==null && noteContent[contentType].trim()!==""){
        p.textContent=noteContent[contentType].trim();
        p.className="user-select-none";
    }
    else{
        p.textContent=contentPlaceholders[contentType];
        p.className="text-secondary fw-lighter user-select-none"
    }
}

function createNoteLabel(noteID,noteContent,checkStatus,noteType){
    // Create elements
    let label = document.createElement('label');
    let div1 = document.createElement('div');
    let input = document.createElement('input');
    let div2 = document.createElement('div');
    

    // Set attributes and content
    label.className = "p-3 shadow-sm rounded-4 d-flex mb-2 bg-highliter";
    input.type = "checkbox";
    input.className = "form-check-input";
    input.disabled=!allowWrite;
    input.checked=checkStatus;
    div2.className = "ms-3";

    if(noteType=="FreeNotes"){
        let p = document.createElement('p');
        p.textContent = noteContent;
        div2.appendChild(p);
    }

    else if(noteType=="AINotes"){
        let span1 = document.createElement('span');
        let p1 = document.createElement('p');
        let span2 = document.createElement('span');
        let p2 = document.createElement('p');
        let span3 = document.createElement('span');
        let p3 = document.createElement('p');
        
        span1.className = span2.className = span3.className = "text-secondary fw-lighter user-select-none";

        span1.textContent = "Question";
        span2.textContent = "Answer";
        span3.textContent = "Response";
        // p1.innerHTML = noteContent["question"].trim();
        // p2.innerHTML = noteContent["answer"];
        // p3.innerHTML = noteContent["response"];

        getContent(p1,noteContent,"question");
        getContent(p2,noteContent,"answer");
        getContent(p3,noteContent,"response");

        div2.appendChild(span1);
        div2.appendChild(p1);
        div2.appendChild(span2);
        div2.appendChild(p2);
        div2.appendChild(span3);
        div2.appendChild(p3);
    }

    // Append elements
    div1.appendChild(input);
    label.appendChild(div1);
    label.appendChild(div2);

    return label
}

function createNoteSectionHeader(subtitle){
    // Create a new h3 element
    let sectionHeader = document.createElement('h3');
    sectionHeader.className = 'mb-2';
    sectionHeader.textContent = subtitle;
    return sectionHeader;
}

function createNoteHeader(subsection){
    // Create a new div element
    let notesDiv = document.createElement('div');
    notesDiv.className = 'rounded-pill bg-body-tertiary p-1 ps-5 m-2 mt-4';

    // Create a new h5 element within the div
    let notesHeader = document.createElement('h5');
    notesHeader.className = 'm-0 p-0';
    notesHeader.textContent = subsection;

    // Append the h5 to the div
    notesDiv.appendChild(notesHeader);
    return notesDiv;
}


function loadParagraphScaffolding(essayRevisionContent){
    var container=document.getElementById("essayContentContainer");
    container.innerHTML="";
    workedEssayContent={};

    essayRevisionContent.forEach(section => {
        let sectionID = section["sectionID"];
        let subtitle = section["subtitle"];
        let paragraphContent = section["paragraph"];
        let paragraphDiv=createParagraphScaffolding(sectionID,subtitle,paragraphContent);
        container.append(paragraphDiv);
        workedEssayContent[sectionID]=paragraphDiv;

        workedEssayContent[sectionID]={};
        workedEssayContent[sectionID]['subtitle']=section["subtitle"];
        workedEssayContent[sectionID]['paragraph']=paragraphDiv;
    });
}

function changeCoverPhoto(photoDirectory){
    var essayPhotoContainer=document.getElementById("essayPhotoContainer");
    essayPhotoContainer.src=photoDirectory;
    finishCoverLoadingState();
}

function changeEssayTitle(essayTitle){
    var essayTitleContainer=document.getElementById("essayTitleContainer");
    essayTitleContainer.classList.remove("placeholder-glow")
    essayTitleContainer.innerText=essayTitle;
}

function loadDraftEssay(draftEssayContent){

    try{document.getElementById("essay-tab").disabled=false;} catch{}

    var draftEssayContainer=document.getElementById("essay-pane");
    var draftEssayContainerMobile=document.getElementById("essay-pane-mob");

    draftEssayContainer.innerHTML="";
    try{draftEssayContainerMobile.innerHTML="";} catch{}

    draftEssayContent=draftEssayContent.split("\n");

    draftEssayContent.forEach(function(paragraph){
        if(paragraph!==null&&paragraph.trim()!==""){
            let p=document.createElement("p");
            p.innerText=paragraph;
            draftEssayContainer.appendChild(p.cloneNode(true));
            try{draftEssayContainerMobile.appendChild(p.cloneNode(true));} catch{}
        }
    })

    draftEssayContainer.appendChild(document.createElement("br"));

    try{draftEssayContainerMobile.appendChild(document.createElement("br"));} catch{}
    
}


function loadNotes(
    smartNotes,
    containers=["note-pane","note-pane-mob"]
){
    //empty the note contents
    workedNoteContent={};
    workedNoteContentClones={};

    //enable the button
    try{document.getElementById("note-tab").disabled=false;} catch{}

    //prepare for clone container
    containers.forEach(function(container){
        workedNoteContentClones[container]={};
    });

    let noteContainerDesktop=document.getElementById("note-pane");
    // noteContainerDesktop.innerHTML=`<div class="align-items-center justify-content-center h-100 w-50 m-auto d-flex flex-column">
    //                         <h1><i class="bi bi-journal-text"></i></h1>
    //                         <p class="text-center">start to write in the scaffolding to see your notes</p>
    //                     </div>`;

    smartNotes.forEach(function(section){ //first loop for the sections
        let sectionID = section["sectionID"];
        let subtitle=section["subtitle"];
        let noteSectionContent=section["noteSectionContent"];
        
        let allNodes={};
        let allNodesClone={};
        let subtitleNode=createNoteSectionHeader(subtitle);
        allNodes["subtitle"]=subtitleNode;

        allNodes["content"]={};

        let subsection1=createNoteHeader("AI Notes");
        allNodes["content"]["AINoteHeader"]=subsection1;

        let subsection2=createNoteHeader("Free Notes");
        allNodes["content"]["FreeNoteHeader"]=subsection2;
        
        allNodes["content"]["AINotes"]={}
        allNodes["content"]["FreeNotes"]={}

        containers.forEach(function(container){
            allNodesClone[container]={"AINotes":{},"FreeNotes":{}}
            // allNodesClone[container]["AINotes"]={};
            // allNodesClone[container]["FreeNotes"]={};
        });

        function noteloadHandler(noteID,noteContents,checkStatus,noteType){
            let note=createNoteLabel(
                noteID=noteID,
                noteContents=noteContents,
                checkStatus=checkStatus,
                noteType=noteType
            );

            //append the master note node
            allNodes["content"][noteType][noteID]=note;
            let inputOfNote=note.childNodes[0].childNodes[0];

            //clone the master note to each container
            containers.forEach(function(container){
                allNodesClone[container][noteType][noteID]=note.cloneNode(true);
                let noteClone=allNodesClone[container][noteType][noteID]
                let inputOfNoteClone=noteClone.childNodes[0].childNodes[0];

                //mimics the change action of one container to other containers and master
                inputOfNoteClone.addEventListener("change",function(){
                    haveUnsaved=true;
                    inputOfNote.checked=inputOfNoteClone.checked;
                    containers.forEach(function(container){
                        let noteClone=allNodesClone[container][noteType][noteID];
                        let otherInputOfNoteClone=noteClone.childNodes[0].childNodes[0];
                        otherInputOfNoteClone.checked=inputOfNote.checked;
                    });
                });
            });

            // inputOfNote.addEventListener("change",function(){
            //     console.log("changed");
            //     containers.forEach(function(container){
            //         let noteClone=allNodesClone[container][noteType][noteID];
            //         let inputOfNoteClone=noteClone.childNodes[0].childNodes[0];
            //         inputOfNoteClone.checked=inputOfNote.checked;
            //     });
            // })
        }

        noteSectionContent["AINotes"].forEach(function(note){
            let noteID=note["id"];
            let noteContents=note["content"];
            let checked=note["checked"];
            noteloadHandler(noteID,noteContents,checked,"AINotes");
        });

        noteSectionContent["freeNotes"].forEach(function(note){
            let noteID=note["id"];
            let noteContents=note["content"];
            let checked=note["checked"];
            noteloadHandler(noteID,noteContents,checked,"FreeNotes");
        });

        workedNoteContent[sectionID]=allNodes;
        containers.forEach(function(container){
            workedNoteContentClones[container][sectionID]=allNodesClone[container];
        });
    });
}

function loadHandler(response){
    console.log(response);
    var saveButton = document.getElementById("saveButton");
    var finalizeButton = document.getElementById("preFinalizeButton");
    var photoViewingWindowButton=document.getElementById("photoViewingWindowButton");
    

    if(response["draftEssay"]!==null){
        var essayTitle=response["draftEssay"]["essayTitle"];
        var photoDirectory=response["draftEssay"]["album"]["coverPhoto"];
        var draftEssayID=response["draftEssay"]["essayID"];
        var draftEssayContent=response["draftEssay"]["essayContent"];
        var essayAlbum=response["draftEssay"]["album"];

        changeEssayTitle(essayTitle);
        changeCoverPhoto(photoDirectory);
        loadDraftEssay(draftEssayContent);

        createCarousel(essayAlbum["photos"],essayAlbum["albumName"]);
        

        selectedDraftID=draftEssayID;
    }
    else{
        finishCoverLoadingState();
        changeEssayTitle("");
    }

    var essayRevisionContent=response["essayRevisionContent"];
    var smartNotes=null;

    if("smartNotes" in response){
        smartNotes=response["smartNotes"];

        if(allowWrite){
            try {var syncNoteButton=document.getElementById('syncNoteButton');
            syncNoteButton.disabled=false;} catch{}
        }
    }

    if(essayRevisionContent!==null){
        loadParagraphScaffolding(essayRevisionContent);
        if(saveButton){
            saveButton.disabled=false;
        }
        if(finalizeButton){
            finalizeButton.disabled=false;
        }
    }
    else{
        showMessageToLink();
    }
    console.log(smartNotes);

    if(smartNotes!==null){
        loadNotes(smartNotes);
    }

    if(!allowWrite){
        updateViewCount("insert",response["viewCount"]);
    }
}

function loadRevisedEssay(){
    photoLoadingState();
    essayTitleLoadingState();
    essayContentLoadingState();
    //this function should send request to python
    return new Promise((resolve,reject)=>{
        $.ajax({
            url:window.location.pathname+"/load/getData",
            type:"GET",
            success:function(response){
                console.log(response);
                allowWrite=response["allowWrite"];
                loadHandler(response);
                loadEssayLinkForPeer(response["essayRevisionID"]);
                activeRevision=response['essayRevisionID'];
                resolve(selectedDraftID);
            },
            error: function(jqXHR, textStatus, errorThrown) {
                notify(jqXHR.responseText);
                showFailedMessage();
                finishCoverLoadingState();
                changeEssayTitle("");
                reject();
        
            }
            
        })
    });
}

function selectDraft(essayCards) {
    var selectButton=document.getElementById("essayDraftSelectButton");

    return new Promise((resolve, reject) => {
    
        for(let essayID in essayCards){
            essayCards[essayID].addEventListener("change",function(){
                if(essayID==selectedDraftID){
                    selectButton.disabled=true;
                }
                else{
                    selectButton.disabled=false;
                }
            })
        }

        selectButton.addEventListener("click",function(){
            var essyDraftID = document.querySelector('input[name="essayDraft"]:checked').value;

            photoLoadingState();
            essayTitleLoadingState();
            essayContentLoadingState();

            //this function should send request to python
                $.ajax({
                    url:"/essayRevision/selectDraft",
                    type:"POST",
                    data:{"draftEssayID":essyDraftID},
                    success:function(response){
                        loadHandler(response);
                        haveUnsaved=true;
                        $("#essayDraftSelectionModal").modal("hide");
                        selectButton.disabled=true;
                        countWords();
                        resolve(selectedDraftID);
                    },
                    error: function(jqXHR, textStatus, errorThrown) {
                        notify(jqXHR.responseText);
                        showFailedMessage();
                        reject();
                    }
            });
        });
    });
}

function photoLoadingState(){
    var photoLoadingStateContainer=document.getElementById("photoLoadingStateContainer");
    photoLoadingStateContainer.classList.remove("d-none");
    setTimeout(() => {
        photoLoadingStateContainer.classList.remove("opacity-0");
    }, "2");
}

function essayTitleLoadingState(){
    var essayTitleContainer=document.getElementById("essayTitleContainer");
    essayTitleContainer.classList.add("placeholder-glow");
    essayTitleContainer.innerHTML=`<span class="placeholder col-6"></span>`;
}

function essayContentLoadingState(){
    var container=document.getElementById("essayContentContainer");
    container.innerHTML="";
    for(let i=0;i<=4;i++){
        let mainDiv = document.createElement('div');
        mainDiv.className = 'shadow-sm rounded-4';

        // Create the scaffolding-header div
        let headerDiv = document.createElement('div');
        headerDiv.className = 'scaffolding-header rounded-4 rounded-bottom-0 p-1 ps-3 pt-3 placeholder-glow';

        // Create the h6 element
        let h6 = document.createElement('h6');
        h6.innerHTML = `<span class="placeholder col-3"></span>
        <span class="placeholder col-7"></span>`;

        // Append the h6 to the header div
        headerDiv.appendChild(h6);

        // Create the paragraph
        let paragraph = document.createElement('p');
        paragraph.className = 'essay-paragraph p-3 placeholder-glow';
        paragraph.innerHTML=`<span class="placeholder col-7"></span>
            <span class="placeholder col-4"></span>
            <span class="placeholder col-4"></span>
            <span class="placeholder col-6"></span>
            <span class="placeholder col-8"></span>`;
        
        mainDiv.appendChild(headerDiv);
        mainDiv.appendChild(paragraph);
        container.appendChild(mainDiv);
    }
}

function saveRevisionHandler(){
    if(saveCooldownState==false){
        var saveButton=document.getElementById("saveButton");
        var currentEssayContent=getCurrentEssayContent();
        var currentNoteContent=getCurrentNoteContent();

        var savingNotifiction=notify(`<div class="spinner-border me-3" role="status"></div><span class="">   saving...</span>`,autoHide=false);

        saveButton.innerHTML=`<div class="spinner-border spinner-border-sm mx-md-3" role="status"></div>`;
        saveButton.disabled=true;
        saveCooldownState=true;

        return $.ajax({
            url:"/essayRevision/save",
            type:"POST",
            data:{
                "draftEssayID":selectedDraftID,
                "essayRevisionID":activeRevision,
                "currentEssayRevisionContent":JSON.stringify(currentEssayContent),
                "currentNoteContent":JSON.stringify(currentNoteContent)
            },
            success:function(){
                savingNotifiction.hide();
                saveButton.innerHTML=`<i class="bi bi-floppy-fill"></i> Save`;
                notify("saved","text-bg-success");
                haveUnsaved=false;
                
                setTimeout(function(){
                    saveCooldownState=false;
                    saveButton.disabled=false;
                },5000)
            },
            error:function(jqXHR, textStatus, errorThrown) {
                notify("An error has occured. error: "+jqXHR.responseText,"text-bg-danger");

                saveButton.innerHTML=`<i class="bi bi-floppy-fill"></i> Save`;
                savingNotifiction.hide();
                saveCooldownState=false;
                saveButton.disabled=false;
            }
        });
    }
    else{
        notify("you can't save repeatedly");
    }
}

var saveCooldownState=false;

function saveRevision(){
    var saveButton=document.getElementById("saveButton");

    saveButton.addEventListener("click",function(){
        saveRevisionHandler();
    });

    document.addEventListener("keydown",e=>{
        if(e.ctrlKey&&e.key=='s'){
            e.preventDefault();
            saveRevisionHandler();
        }
    })
}

function finalizeRevision(){
    var finalizeButton=document.getElementById("finalizeButton");

    finalizeButton.addEventListener("click",function(){
        saveCooldownState=false;
        saveRevisionHandler().done(function(){
            var finalizingNotifiction=notify(`<div class="spinner-border me-3" role="status"></div><span class="">   finalizing...</span>`,autoHide=false);
            $.ajax({
                url:"/essayRevision/finalize",
                type:"POST",
                data:{"essayRevisionID":activeRevision},
                success:function(){
                    finalizingNotifiction.hide();
                    notify("finalizing success","bg-text-success");
                    window.location.replace("/");
                },
                error:function(jqXHR){
                    finalizingNotifiction.hide();
                    notify("An error has occured. error: "+jqXHR.responseText,"text-bg-danger");
                }



            });
        });

    })
}

function countWords() {
    var allWords=0;
    for(let sectionID in workedEssayContent){
        let paragraphContent=workedEssayContent[sectionID]['paragraph'].childNodes[1].textContent;
        let count=0;
        if(paragraphContent!=="type the paragraph here..."){
            words=paragraphContent.trim().split(" ");
            let nonEmptyWords = words.filter(function(str) { return str != "" });
            count = nonEmptyWords.length;
        }
        else{
            count=0;
        }
        allWords=allWords+count;
        
    }
    document.getElementById('wordCount').innerHTML = allWords;
}

function getCurrentEssayContent(){
    var currentEssayContent=[]
    for(let sectionID in workedEssayContent){
        // let paragraphContent=workedEssayContent[sectionID].childNodes[1].textContent;
        let paragraphContent=workedEssayContent[sectionID]['paragraph'].childNodes[1].textContent;
        
        if(paragraphContent==contentPlaceholders["paragraph"]){
            paragraphContent=null;
        }
        
        // let subtitle=workedEssayContent[sectionID].childNodes[0].childNodes[0].textContent;
        let subtitle=workedEssayContent[sectionID]['subtitle'];
        currentEssayContent.push({
            "sectionID":sectionID,
            "subtitle":subtitle,
            "paragraph":paragraphContent
        });
    }
    return currentEssayContent;
}

function getCurrentNoteContent(){

    var currentNoteContent=[];
    for(let sectionID in workedNoteContent){
        let noteSection={"sectionID":sectionID};

        let notes=workedNoteContent[sectionID];
        noteSection["subtitle"]=notes["subtitle"].innerText;

        let AINotes=notes["content"]["AINotes"];
        let freeNotes=notes["content"]["FreeNotes"];

        let noteSectionContent={};
        
        noteSectionContent["AINotes"]=[];

        for(let AINoteID in AINotes){
            let AINote={"id":AINoteID};
            AINote["content"]={};

            AINote["content"]["question"]=AINotes[AINoteID].childNodes[1].childNodes[1].innerText;
            AINote["content"]["answer"]=AINotes[AINoteID].childNodes[1].childNodes[3].innerText;
            AINote["content"]["response"]=AINotes[AINoteID].childNodes[1].childNodes[5].innerText;

            for(contentType in ["question,answer,response"]){
                if(AINote["content"][contentType]==contentPlaceholders[contentType]){
                    AINote["content"][contentType]=null;
                }
            }

            AINote["checked"]=AINotes[AINoteID].childNodes[0].childNodes[0].checked;

            noteSectionContent["AINotes"].push(AINote);
        }

        noteSectionContent["freeNotes"]=[];

        for(let freeNoteID in freeNotes){
            let freeNote={"id":freeNoteID};
            freeNote["content"]=freeNotes[freeNoteID].childNodes[1].childNodes[0].innerText;
            freeNote["checked"]=freeNotes[freeNoteID].childNodes[0].childNodes[0].checked;

            noteSectionContent["freeNotes"].push(freeNote);
        }

        noteSection["noteSectionContent"]=noteSectionContent;

        currentNoteContent.push(noteSection);
    }
    console.log(currentNoteContent)
    return currentNoteContent;
}

function throttle(func, delay, message) {
    let lastCall = 0;
    return function() {
        const now = Date.now();
        if (now - lastCall < delay) {
            notify(message,"text-bg-warning")
        }
        lastCall = now;
        return func.apply(this, arguments);
    }
}

function showMessageToLink(){
    var essayContentContainer=document.getElementById("essayContentContainer");
    if(allowWrite){
    essayContentContainer.innerHTML=`
        <div class="align-items-center justify-content-center h-100 w-50 m-auto d-flex flex-column">
            <h1><i class="bi bi-journal-text"></i></h1>
            <p class="text-center">Start by linking one essay draft</p>
        </div>
    `;
    }
    else{
        essayContentContainer.innerHTML=`
        <div class="align-items-center justify-content-center h-100 w-50 m-auto d-flex flex-column">
            <h1><i class="bi bi-journal-text"></i></h1>
            <p class="text-center">Nothing to see here</p>
        </div>
    `;
    }
}

function finishCoverLoadingState(){
    var photoLoadingStateContainer=document.getElementById("photoLoadingStateContainer");
    photoLoadingStateContainer.classList.add("opacity-0");
    setTimeout(() => {
        photoLoadingStateContainer.classList.add("d-none");
    }, "2");
}

function showFailedMessage(){
    var container=document.getElementById("essayContentContainer");
    container.innerHTML=`
    <div class="align-items-center justify-content-center h-100 w-50 m-auto d-flex flex-column">
                        <h1><i class="bi bi-exclamation-octagon-fill"></i></h1>
                        <p class="text-center">Failed to load essay, please reload the page</p>
                        <p class="text-center">If this issue persist, please contact the teacher</p>
                        </div>`;
    workedEssayContent={};
}

function haveUnsavedCheck(){
    window.addEventListener("beforeunload", function(e) {
        if (haveUnsaved) {
            const warningMessage = "Warning, you have unsaved content.";
            e.preventDefault();
            return warningMessage;
        }
    });
     
}

function increaseViewCount(){
    $.ajax({
        url:window.location.pathname+"/increaseViewCount",
        type:"GET",
        success:function(response){
            switch(response["viewCountCode"]){
                case 1:
                    notify("you have read your friend's work. Increasing the view count");
                    updateViewCount("increase",1);
                    break;
                case 0:
                    notify("you are reading your own essay");
                    break;
            }
        },
        error:function(){

        },
        complete:function(){

        }
    });
}

function syncNote(){
    var syncButton=document.getElementById("syncNoteButton");
    let syncButtonInner=syncButton.innerHTML;
    
    syncButton.addEventListener('click',function(){
        syncButton.disabled=true;
        syncButton.innerHTML=`<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>`;
        $.ajax({
            url:window.location.pathname+"/syncNote",
            type:"GET",
            success:function(response){
                loadNotes(response);
                let noteContainers=["note-pane","note-pane-mob"]
                for(let noteContainer of noteContainers){
                    let noteContainerDOM=document.getElementById(noteContainer);
                    noteContainerDOM.innerHTML=`<div class="p-3 h-100 d-flex flex-column justify-content-center align-items-center"><h1><i class="bi bi-journal-text"></i></h1><p class="text-center">Note has just been synced. Start to write in the scaffolding to see your notes</p></div>`;
                }
                
                notify("note synced","bg-success text-white");
            },
            error:function(jqXHR){
                notify("error: "+jqXHR.responseText,"bg-danger text-white");
            },
            complete:function(){
                syncButton.disabled=false;
                syncButton.innerHTML=syncButtonInner;
            }
            
        })
    })
}

function updateViewCount(updateType,number=1){
    viewCountContainer=document.getElementById("viewCount");
    switch(updateType){
        case "insert":
            viewCountContainer.innerText=number;
            break;
        case "increase":
            viewCountContainer.innerText=parseInt(viewCountContainer.innerText)+number;
    }
}

function loadEssayLinkForPeer(essayRevisionID){
    var essayURLContainer=document.getElementById("essayURL");
    var host=window.location.host;
    var link=host+"/friendEssay/"+essayRevisionID;

    
    if(essayURLContainer){
        essayURLContainer.innerText=link;

        let message = encodeURIComponent("Hey, check out this amazing essay! "+link);
        document.getElementById('whatsappLink').href = 'https://wa.me/?text=' + message;
        document.getElementById('outlookLink').href = 'mailto:?subject=Ligmap%20share&body=' + message;


        var copyButton = document.getElementById("copyButton");

        copyButton.addEventListener("click", function() {
            navigator.clipboard.writeText(link).then(() => {
                notify("link copied to clipboard")
            }).catch(err => {
                console.error('Could not copy text: ', err);
            });
        });
    }
}
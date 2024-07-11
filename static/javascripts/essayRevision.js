var selectedDraftID=null;
var workedEssayContent={};
var workedNoteContent={};
var workedNoteContentClones={};

function createParagraphScaffolding(sectionID,subtitle,paragraphContent){
    let mainDiv = document.createElement('div');
    mainDiv.className = 'shadow-sm rounded-4 bg-highliter';

    // Create the scaffolding-header div
    let headerDiv = document.createElement('div');
    headerDiv.className = 'scaffolding-header rounded-4 rounded-bottom-0 p-1 ps-3 pt-3';

    // Create the h6 element
    let h6 = document.createElement('h6');
    h6.textContent = subtitle;

    // Append the h6 to the header div
    headerDiv.appendChild(h6);

    // Create the paragraph
    let paragraph = document.createElement('p');
    paragraph.contentEditable = 'plaintext-only';
    paragraph.className = 'essay-paragraph p-3';
    if(paragraphContent!==""&&paragraphContent!==null){
        paragraph.innerText=paragraphContent;
    }
    else{
        paragraph.textContent = 'type the paragraph here...'; // Set initial placeholder text
        paragraph.style.color = '#888'; // Set initial placeholder text color
    }
    

    paragraph.addEventListener("focus",function(){
        if (this.textContent === 'type the paragraph here...') { // If it's the placeholder
            this.textContent = ''; // Clear the placeholder
            this.style.removeProperty("color"); // Reset the color
        }
        headerDiv.style.backgroundImage="linear-gradient(140deg, rgba(144, 243, 254, 0.432) 0%, rgba(154, 115, 181, 0.205) 44%, rgba(0,0,0,0) 100%)";
        renderNotes(sectionID);
    });

    paragraph.addEventListener("blur",function(){
        if (this.textContent === '') { // If nothing was entered
            this.textContent = 'type the paragraph here...'; // Reset the placeholder
            this.style.color = '#888'; // Reset the color
        }
        headerDiv.style.backgroundImage="";
    });

    // Append the header and paragraph to the main div
    mainDiv.appendChild(headerDiv);
    mainDiv.appendChild(paragraph);

    return mainDiv
}



function renderNotesHandler(noteContainer,workedNoteSection,workedNoteSectionClone){
    // noteContainer.appendChild(workedNoteSection["subtitle"]);
    // noteContainer.appendChild(workedNoteSection["content"]["AINoteHeader"]);
    // for(let AINoteID in workedNoteSection["content"]["AINotes"]){
    //     noteContainer.appendChild(workedNoteSection["content"]["AINotes"][AINoteID]);
    // }
    // noteContainer.appendChild(workedNoteSection["content"]["FreeNoteHeader"]);
    // for(let FreeNoteID in workedNoteSection["content"]["FreeNotes"]){
    //     noteContainer.appendChild(workedNoteSection["content"]["FreeNotes"][FreeNoteID]);
    // }
    // function noteInputCloner(notes,noteType){
    //     clones[noteType]={};
    //     for(let noteID in notes){
    //         let note=notes[noteID];
    //         let noteClone=note.cloneNode(true);
    //         let inputOfNote=note.childNodes[0].childNodes[0];
    //         let inputOfNoteClone=noteClone.childNodes[0].childNodes[0];
    
    //         //also change the original if the clone is changed
    //         inputOfNoteClone.addEventListener("change",function(){
    //             console.log("changed");
    //             inputOfNote.checked=inputOfNoteClone.checked;
    //             console.log(inputOfNote.checked);
    //         })
    //         clones[noteType][noteID]=inputOfNoteClone;
            
    //         noteContainer.appendChild(noteClone);
    //     }
    // }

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

    noteContainer.appendChild(FreeNoteHeader.cloneNode(true));

    // noteInputCloner(FreeNotes,"FreeNotes");
    for(let noteID in FreeNotes){
        noteContainer.appendChild(FreeNotes[noteID]);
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
    noteContainerMobile.innerHTML="";
    
    renderNotesHandler(noteContainerDesktop,workedNoteSection,workedNoteSectionCloneDesktop);
    renderNotesHandler(noteContainerMobile,workedNoteSection,workedNoteSectionCloneMobile);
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
    span1.className = span2.className = span3.className = "text-secondary fw-lighter";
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

function createNoteLabel(noteID,noteType){
    // Create elements
    let label = document.createElement('label');
    let div1 = document.createElement('div');
    let input = document.createElement('input');
    let div2 = document.createElement('div');
    

    // Set attributes and content
    label.className = "p-3 shadow-sm rounded-4 d-flex mb-2 bg-highliter";
    input.type = "checkbox";
    input.className = "form-check-input";
    input.checked=false;
    div2.className = "ms-3";

    if(noteType=="FreeNotes"){
        let p = document.createElement('p');
        p.textContent = "content";
        div2.appendChild(p);
    }

    else if(noteType=="AINotes"){
        let span1 = document.createElement('span');
        let p1 = document.createElement('p');
        let span2 = document.createElement('span');
        let p2 = document.createElement('p');
        let span3 = document.createElement('span');
        let p3 = document.createElement('p');
        
        span1.className = span2.className = span3.className = "text-secondary fw-lighter";

        span1.textContent = "Question";
        span2.textContent = "Answer";
        span3.textContent = "Response";
        p1.textContent = "content";
        p2.textContent = "content";
        p3.textContent = "content";

        div2.appendChild(span1);
        div2.appendChild(p1);
        div2.appendChild(span2);
        div2.appendChild(p2);
        div2.appendChild(span3);
        div2.appendChild(p3);
    }

    input.addEventListener("change",function(){
        console.log("changed");
        // workedNoteContentClones.forEach(function(clones){
            
        //     clones["FreeNote"][noteID].checked=input.checked;
        // });

    });

    // Append elements
    div1.appendChild(input);
    label.appendChild(div1);
    label.appendChild(div2);

    return label
}

function createFreeNoteLabel(noteID){
    // Create elements
    let label = document.createElement('label');
    let div1 = document.createElement('div');
    let input = document.createElement('input');
    let div2 = document.createElement('div');
    let p = document.createElement('p');

    // Set attributes and content
    label.className = "p-3 shadow-sm rounded-4 d-flex mb-2 bg-highliter";
    input.type = "checkbox";
    input.className = "form-check-input";
    div2.className = "ms-3";
    p.textContent = "content";

    input.addEventListener("change",function(){
        console.log("changed");
        // workedNoteContentClones.forEach(function(clones){
            
        //     clones["FreeNote"][noteID].checked=input.checked;
        // });

    });

    // Append elements
    div1.appendChild(input);
    div2.appendChild(p);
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
    });
}

function changeCoverPhoto(photoDirectory){
    var essayPhotoContainer=document.getElementById("essayPhotoContainer");
    essayPhotoContainer.src=photoDirectory;
    var photoLoadingStateContainer=document.getElementById("photoLoadingStateContainer");
    photoLoadingStateContainer.classList.add("opacity-0");
    setTimeout(() => {
        photoLoadingStateContainer.classList.add("d-none");
    }, "2");
}

function changeEssayTitle(essayTitle){
    var essayTitleContainer=document.getElementById("essayTitleContainer");
    essayTitleContainer.classList.remove("placeholder-glow")
    essayTitleContainer.innerText=essayTitle;
}

function loadNotes(
    smartNotes,
    containers=["note-pane","note-pane-mob"]
){
    containers.forEach(function(container){
        workedNoteContentClones[container]={};
    });

    smartNotes.forEach(function(section){
        let sectionID = section["sectionID"];
        let subtitle=section["subtitle"];
        let noteSectionContent=section["noteSectionContent"];
    })

    for(let i=0;i<=4;i++){ //first loop for the sections
        let allNodes={};
        let allNodesClone={};
        let subtitleNode=createNoteSectionHeader("header sample "+(i+1));
        allNodes["subtitle"]=subtitleNode;

        allNodes["content"]={};

        let subsection1=createNoteHeader("AI Notes");
        allNodes["content"]["AINoteHeader"]=subsection1;
        let subsection2=createNoteHeader("Free Notes");
        allNodes["content"]["FreeNoteHeader"]=subsection2;
        
        allNodes["content"]["AINotes"]={}
        allNodes["content"]["FreeNotes"]={}

        containers.forEach(function(container){
            allNodesClone[container]={}
            allNodesClone[container]["AINotes"]={};
            allNodesClone[container]["FreeNotes"]={};
        });

        function noteloadHandler(noteID,noteType){
            let note=createNoteLabel(
                noteID=noteID,
                noteType=noteType
            );

            allNodes["content"][noteType][noteID]=note;
            let inputOfNote=note.childNodes[0].childNodes[0];

            containers.forEach(function(container){
                allNodesClone[container][noteType][noteID]=note.cloneNode(true);
                let noteClone=allNodesClone[container][noteType][noteID]
                let inputOfNoteClone=noteClone.childNodes[0].childNodes[0];

                inputOfNoteClone.addEventListener("change",function(){
                    console.log("changed");
                    inputOfNote.checked=inputOfNoteClone.checked;
                    console.log(inputOfNote.checked);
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

        for(let a=0;a<=2;a++){
            noteloadHandler(a,"AINotes")
        }
        
        for(let a=0;a<=5;a++){
            noteloadHandler(a,"FreeNotes")
        }

        workedNoteContent[i+1]=allNodes;
        containers.forEach(function(container){
            workedNoteContentClones[container][i+1]=allNodesClone[container];
        });
    }

}

function loadNotes2(
    smartNotes,
    containers=["note-pane","note-pane-mob"]
){
    containers.forEach(function(container){
        workedNoteContentClones[container]={};
    });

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
            allNodesClone[container]={}
            allNodesClone[container]["AINotes"]={};
            allNodesClone[container]["FreeNotes"]={};
        });

        function noteloadHandler(noteID,noteType){
            let note=createNoteLabel(
                noteID=noteID,
                noteType=noteType
            );

            allNodes["content"][noteType][noteID]=note;
            let inputOfNote=note.childNodes[0].childNodes[0];

            containers.forEach(function(container){
                allNodesClone[container][noteType][noteID]=note.cloneNode(true);
                let noteClone=allNodesClone[container][noteType][noteID]
                let inputOfNoteClone=noteClone.childNodes[0].childNodes[0];

                inputOfNoteClone.addEventListener("change",function(){
                    console.log("changed");
                    inputOfNote.checked=inputOfNoteClone.checked;
                    console.log(inputOfNote.checked);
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

        noteSectionContent["AINotes"].forEach(function(noteID){
            noteloadHandler(noteID,"AINotes");
        });

        for(let a=0;a<=2;a++){
            noteloadHandler(a,"AINotes")
        }
        
        for(let a=0;a<=5;a++){
            noteloadHandler(a,"FreeNotes")
        }

        workedNoteContent[sectionID]=allNodes;
        containers.forEach(function(container){
            workedNoteContentClones[container][sectionID]=allNodesClone[container];
        });
    });

}

function loadRevisedEssay(){
    //this function should send request to python
    return new Promise((resolve,reject)=>{
        //sample vars
        var sampleEssayRevisionTitle="sample title";
        var sampleEssayRevisionContent=[
            {
                "sectionID":1,
                "subtitle":"sample scaffolding header 1",
                "paragraph":"sample paragraph 1"
            },
            {
                "sectionID":2,
                "subtitle":"sample scaffolding header 2",
                "paragraph":"sample paragraph 2"
            },
            {
                "sectionID":3,
                "subtitle":"sample scaffolding header 3",
                "paragraph":"sample paragraph 3"
            },
            {
                "sectionID":4,
                "subtitle":"sample scaffolding header 4",
                "paragraph":null
            },
            {
                "sectionID":5,
                "subtitle":"sample scaffolding header 5",
                "paragraph":"sample paragraph 5"
            },
        ];
        var sampleImage="https://media.istockphoto.com/id/1672317574/photo/ama-dablam-mountain-peak.webp?b=1&s=170667a&w=0&k=20&c=Ea8yDEHpUemrRuMZUKGPDBE11YTWVksIupMN8FkEBf8=";
        var sampleEssayID=6;
        var sampleNotes=[
            {
                "sectionID": "1",
                "subtitle": "header sample 1",
                "noteSectionContent": {
                    "AINotes": [
                        {
                            "id": "0",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": true
                        },
                        {
                            "id": "1",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        }
                    ],
                    "freeNotes": [
                        {
                            "id": "0",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "3",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "4",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "5",
                            "content": "content",
                            "checked": false
                        }
                    ]
                }
            },
            {
                "sectionID": "2",
                "subtitle": "header sample 2",
                "noteSectionContent": {
                    "AINotes": [
                        {
                            "id": "0",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        }
                    ],
                    "freeNotes": [
                        {
                            "id": "0",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "3",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "4",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "5",
                            "content": "content",
                            "checked": false
                        }
                    ]
                }
            },
            {
                "sectionID": "3",
                "subtitle": "header sample 3",
                "noteSectionContent": {
                    "AINotes": [
                        {
                            "id": "0",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        }
                    ],
                    "freeNotes": [
                        {
                            "id": "0",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "3",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "4",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "5",
                            "content": "content",
                            "checked": false
                        }
                    ]
                }
            },
            {
                "sectionID": "4",
                "subtitle": "header sample 4",
                "noteSectionContent": {
                    "AINotes": [
                        {
                            "id": "0",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        }
                    ],
                    "freeNotes": [
                        {
                            "id": "0",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "3",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "4",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "5",
                            "content": "content",
                            "checked": false
                        }
                    ]
                }
            },
            {
                "sectionID": "5",
                "subtitle": "header sample 5",
                "noteSectionContent": {
                    "AINotes": [
                        {
                            "id": "0",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": {
                                "question": "content",
                                "answer": "content",
                                "response": "content"
                            },
                            "checked": false
                        }
                    ],
                    "freeNotes": [
                        {
                            "id": "0",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "1",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "2",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "3",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "4",
                            "content": "content",
                            "checked": false
                        },
                        {
                            "id": "5",
                            "content": "content",
                            "checked": false
                        }
                    ]
                }
            }
        ];
        
        $.ajax({
            url:"/essayRevision/load",
            type:"GET",
            success:function(response){
                console.log(response)
                // var essayTitle=sampleEssayRevisionTitle;
                // var essayRevisionContent=sampleEssayRevisionContent;
                // var photoDirectory=sampleImage;
                // var draftEssayID=sampleEssayID;
                // var smartNotes=sampleNotes;

                var essayTitle=response["draftEssay"]["essayTitle"];
                var essayRevisionContent=response["essayRevisionContent"];
                var photoDirectory=response["draftEssay"]["album"]["coverPhoto"];
                var draftEssayID=response["draftEssay"]["essayID"];
                var smartNotes=response["smartNotes"];

                changeEssayTitle(essayTitle);
                loadParagraphScaffolding(essayRevisionContent);
                changeCoverPhoto(photoDirectory);

                loadNotes(smartNotes);

                selectedDraftID=draftEssayID;
                
                resolve(draftEssayID);
            },
            error: function(jqXHR, textStatus, errorThrown) {
                notify(jqXHR.responseText);
                showFailedMessage();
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
            photoLoadingState();
            essayTitleLoadingState();
            essayContentLoadingState();

            var essyDraftID = document.querySelector('input[name="essayDraft"]:checked').value;
            //this function should send essayDraftID to python
            //but DO NOT modify the database until the user save it
            //and should get the scaffolding data, note data, and image data
            var sampleNewTitle="new title"
            var sampleNewImage="https://images.pexels.com/photos/417173/pexels-photo-417173.jpeg?cs=srgb&dl=pexels-pixabay-417173.jpg&fm=jpg";
            var sampleNewScaffoldingData=[
                {
                    "sectionID":6,
                    "subtitle":"sample scaffolding header 6",
                    "paragraph":null
                },
                {
                    "sectionID":7,
                    "subtitle":"sample scaffolding header 7",
                    "paragraph":null
                },
                {
                    "sectionID":8,
                    "subtitle":"sample scaffolding header 8",
                    "paragraph":null
                },
                {
                    "sectionID":9,
                    "subtitle":"sample scaffolding header 9",
                    "paragraph":null
                },
                {
                    "sectionID":10,
                    "subtitle":"sample scaffolding header 10",
                    "paragraph":null
                },
            ];

            selectedDraftID=essyDraftID;
            var newScaffoldingData=sampleNewScaffoldingData;
            var newPhoto=sampleNewImage;
            var newEssayTitle=sampleNewTitle;

            changeEssayTitle(newEssayTitle);
            loadParagraphScaffolding(newScaffoldingData);
            changeCoverPhoto(newPhoto);

            $("#essayDraftSelectionModal").modal("hide");
            selectButton.disabled=true;

            console.log("selected:"+essyDraftID);
            resolve(essyDraftID);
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

function saveRevision(){
    var saveButton=document.getElementById("saveButton");
    saveButton.addEventListener("click",function(){
        var currentEssayContent=getCurrentEssayContent();
        console.log("draft essayID: "+selectedDraftID)
        console.log(currentEssayContent);
        var currentNoteContent=getCurrentNoteContent();
        console.log(JSON.stringify(currentNoteContent));
        $.ajax({
            url:"/essayRevision/save",
            type:"POST",
            data:{
                "draftEssayID":selectedDraftID,
                "currentEssayRevisionContent":JSON.stringify(currentEssayContent),
                "currentNoteContent":JSON.stringify(currentNoteContent)
            },
            success:function(){

            },
            error:function(response){

            }
        })

        // console.log(workedNoteContent);

        
       
    });
}

function getCurrentEssayContent(){
    var currentEssayContent=[]
    for(let sectionID in workedEssayContent){
        let paragraphContent=workedEssayContent[sectionID].childNodes[1].textContent;
        let subtitle=workedEssayContent[sectionID].childNodes[0].childNodes[0].textContent;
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
    return currentNoteContent;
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
var selectedDraftID=null;
var workedEssayContent={};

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
        renderNotes();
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


function renderNotes(){
    let mainDiv = document.createElement('div');
    mainDiv.className = 'shadow-sm rounded-4';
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

function createFreeNoteLabel(){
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

    // Append elements
    div1.appendChild(input);
    div2.appendChild(p);
    label.appendChild(div1);
    label.appendChild(div2);

    return label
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

function loadRevisedEssay(){
    //this function should send request to python
    return new Promise((resolve)=>{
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
        var sampleImage="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRrc9x3DKRrOPJZil4gF_NdqMGo3TyklmLO4Q&s";
        var sampleEssayID=6;

        
        var essayContentContainer=document.getElementById("essayContentContainer");
        

        var essayRevisionTitle=sampleEssayRevisionTitle;
        var essayRevisionContent=sampleEssayRevisionContent;
        var photoDirectory=sampleImage;
        var essayID=sampleEssayID;

        changeEssayTitle(essayRevisionTitle)
        loadParagraphScaffolding(essayRevisionContent);
        changeCoverPhoto(photoDirectory);

        selectedDraftID=essayID;
        
        resolve(essayID);
    });
}
function selectDraftRestrictor(){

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
            var sampleNewImage="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ3yTZY50YKSLCuYMlpxdHYfE3hRDBLKFUn6Q&s";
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
        console.log(selectedDraftID);
        getCurrentEssayContent();
        
       
    });
}

function getCurrentEssayContent(){
    var currentEssayContent=[]
    for(sectionID in workedEssayContent){
        let paragraphContent=workedEssayContent[sectionID].childNodes[1].textContent;
        let subtitle=workedEssayContent[sectionID].childNodes[0].childNodes[0].textContent;
        currentEssayContent.push({
            "sectionID":sectionID,
            "subtitle":subtitle,
            "paragraph":paragraphContent
        });
    }
    console.log(workedEssayContent);
    console.log(currentEssayContent);
}
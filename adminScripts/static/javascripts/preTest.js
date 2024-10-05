var activeTestID;

function createStatusCard(studentStatus,type){
    let doneField={"pre-test":"preTestDone","post-test":"postTestDone"};

    let card=document.createElement("div");
    card.className="col-12 col-lg-3 col-md-4 col-sm-6 d-flex flex-column justify-content-center align-items-center border rounded-4 p-3";
    let usernameSpan=document.createElement("span");
    usernameSpan.className="text-center fs-5 mb-2";
    let realNameSpan=document.createElement("span");
    realNameSpan.className="text-center mb-3 overflow-hidden text-secondary";
    realNameSpan.style.height='2lh';
    let doneStatusSpan=document.createElement("span");
    usernameSpan.innerText=studentStatus['username'];
    realNameSpan.innerText=studentStatus['realName'];
    let icon=`<i class="bi bi-exclamation-circle-fill"></i>`
    doneStatusSpan.className="text-danger fs-3";
    doneStatusSpan.title="not done";

    if(studentStatus[type+'TestDone']){
        icon=`<i class="bi bi-check-circle-fill"></i>`
        doneStatusSpan.classList.remove("text-danger");
        doneStatusSpan.classList.add("text-success");
        doneStatusSpan.title="submitted";
    }


    doneStatusSpan.innerHTML=icon;

    let resetButton=document.createElement("button");
    resetButton.innerHTML=`reset`;
    resetButton.className="btn-sm btn rounded-pill btn-danger ms-2 collapse";
    resetButton.disabled=!studentStatus[type+'TestDone'];
    resetButton.id="reset-"+studentStatus["username"];

    let resetButtonCover=document.createElement("button");
    resetButtonCover.innerHTML=`<i class="bi bi-bootstrap-reboot"></i>`;
    resetButtonCover.className="btn-sm btn rounded-pill btn-outline-primary ms-2";
    resetButtonCover.setAttribute("data-bs-toggle","collapse")
    resetButtonCover.setAttribute("href","#reset-"+studentStatus["username"])
    resetButtonCover.setAttribute("role","button")
    resetButtonCover.setAttribute("aria-expanded","false")

    resetButton.addEventListener("click",function(){
        let resetButtonInner=resetButton.innerHTML;
        resetButton.disabled=true;
        resetButton.innerHTML=`<div class="spinner-border" role="status"><span class="sr-only">Loading...</span></div>`;
        $.ajax({
            url:"/teacher/"+type+"-test/checkStatus/reset",
            method:"POST",
            data:{"username":studentStatus['username']},
            success:function(){
                console.log(studentStatus['username']);
                doneStatusSpan.className="text-danger fs-3";
                let icon=`<i class="bi bi-exclamation-circle-fill"></i>`
                doneStatusSpan.classList.remove("text-success");
                doneStatusSpan.classList.add("text-danger");
                doneStatusSpan.title="not done";
                doneStatusSpan.innerHTML=icon;
                resetButton.innerHTML=resetButtonInner;
            }
        })
    });

    let statusDiv=document.createElement('div');
    statusDiv.className="d-flex";
    statusDiv.append(doneStatusSpan);
    statusDiv.append(resetButtonCover);
    statusDiv.append(resetButton);

    card.appendChild(usernameSpan);
    card.appendChild(realNameSpan);
    card.appendChild(statusDiv);

    return card;
}

function createEssayViewer(essayContent,scores,gradeButton,type){
    let modalBody=document.getElementById("modalBody");
    let wordCounter=document.getElementById("wordCount");
    modalBody.innerHTML="";

    let container=document.createElement('div');
    let essayBody=document.createElement('div');

    let essayContentParagraphs=essayContent.split('\n');

    let wordCount=0;
    for(let index=0;index<=essayContentParagraphs.length-1;index++){
        if(essayContentParagraphs[index]!==null&&essayContentParagraphs[index].trim()!==''){
            let p=document.createElement('p');
            let span=document.createElement('span');
            span.className="text-secondary";
            p.textContent=essayContentParagraphs[index];

            let words = essayContentParagraphs[index].trim().split(" ");
            let nonEmptyWords = words.filter(function(str) { return str != "" });
            let count = nonEmptyWords.length;
            wordCount=wordCount+count;

            let pNum=index+1;
            span.textContent="paragraph "+pNum;
            essayBody.append(span);
            essayBody.appendChild(p);
        }
    }
    container.appendChild(essayBody);
    wordCounter.textContent=wordCount;

    modalBody.appendChild(container);

    getScoringRubric(function(scoringRubric){
        let submitButtonContainer=document.getElementById("submitButtonContainer");
        submitButtonContainer.innerHTML="";
        let scoreFields={}
        for(let rubric of scoringRubric){
            scoreFields[rubric]=document.getElementById(rubric);
            scoreFields[rubric].value=scores[rubric];
        }

        let submitButton=document.createElement("button");
        submitButton.className="btn btn-primary ms-3";
        submitButton.textContent="submit";

        submitButtonContainer.appendChild(submitButton);

        submitEssayScore("/teacher/"+type+"-test/submitScore",getCurrentActiveTest,scoringRubric,scoreFields,submitButton,gradeButton);

    });
}

function loadTest(testID,gradeButton,type){
    activeTestID=testID;
    $.ajax({
        url:"/teacher/"+type+"-test/load",
        type:"POST",
        data:{"testID":testID},
        success:function(response){
            let essayContent=response["essayContent"];
            let scores=response["scores"];
            createEssayViewer(essayContent,scores,gradeButton,type);
        },
        error:function(jqXHR){

        }
    })
}

function getCurrentActiveTest(){
    return activeTestID;
}

function createTestTable(testData,type){

    // Create the table element
    let table = document.createElement('table');
    table.className = 'table';

    // Create the table head
    let thead = document.createElement('thead');
    let headerRow = document.createElement('tr');
    headerRow.className="sticky-top";
    let headers = [type+'testID', 'content', 'score'];

    headers.forEach(headerText => {
        let th = document.createElement('th');
        th.scope = 'col';
        th.textContent = headerText;
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);

    // Create the table body
    let tbody = document.createElement('tbody');

    for(let preTestDatum of testData ?? []){
        let row = document.createElement('tr');

        let preTestIDColumn=document.createElement('td');
        let essayContentColumn=document.createElement('td');
        let scoreColumn=document.createElement('td');

        preTestIDColumn.textContent=preTestDatum[type+"testID"];
        essayContentColumn.textContent=preTestDatum["essayContent"]+"...";

        let gradeButton=document.createElement("a");

        if(preTestDatum["graded"]){
            gradeButton.textContent=preTestDatum["overall"];
            gradeButton.style.cursor="pointer";
            gradeButton.className="text-primary";
            scoreColumn.appendChild(gradeButton);
        }
        else{
            gradeButton.className="btn btn-primary";
            gradeButton.textContent="grade";

            scoreColumn.appendChild(gradeButton);
        }

        gradeButton.setAttribute("data-bs-toggle","modal");
        gradeButton.setAttribute("data-bs-target","#scoringModal");

        

        gradeButton.addEventListener("click",function(){
            loadTest(preTestDatum[type+"testID"],gradeButton,type);
        });

        row.appendChild(preTestIDColumn);
        row.appendChild(essayContentColumn);
        row.appendChild(scoreColumn)

        tbody.appendChild(row);
    }

    // Append the head and body to the table
    table.appendChild(thead);
    table.appendChild(tbody);

    // Append the table to the DOM
    return table
}



// function getTestStatus(activeFilter,type){
//     let activeUserGroups;

//     if("userGroup" in activeFilter){
//         activeUserGroups=activeFilter["userGroup"];
//         activeUserGroups=JSON.stringify(activeUserGroups);
//     }
//     else{
//         activeUserGroups=null;
//     }

//     dataContainer.innerHTML="";
//     return $.ajax({
//         url:"/teacher/"+type+"-test/checkStatus/getStatus",
//         type:"POST",
//         data:{'userGroupFilter':activeUserGroups},
//         success:function(response){
//             dataContainer.innerHTML="";
//             let cardContainer=document.createElement("div");
//             cardContainer.className="row";
//             for(studentStatus of response["studentStatus"]){
//                 cardContainer.appendChild(createStatusCard(studentStatus));
//             }
//             dataContainer.appendChild(cardContainer);
//         },
//         error:function(){

//         }
//     })
// }

function getAbilityTestStatus(activeFilter,type){
    let activeUserGroups;

    if("userGroup" in activeFilter){
        activeUserGroups=activeFilter["userGroup"];
        activeUserGroups=JSON.stringify(activeUserGroups);
    }
    else{
        activeUserGroups=null;
    }

    dataContainer.innerHTML="";
    return $.ajax({
        url:"/teacher/"+type+"-test/checkStatus/getStatus",
        type:"POST",
        data:{'userGroupFilter':activeUserGroups},
        success:function(response){
            dataContainer.innerHTML="";
            let cardContainer=document.createElement("div");
            cardContainer.className="row";
            for(studentStatus of response["studentStatus"]){
                cardContainer.appendChild(createStatusCard(studentStatus,type));
            }
            dataContainer.appendChild(cardContainer);
        },
        error:function(){

        }
    })
}

//TODO: make pre-test scoring mechanism
//browsing
//scoring

function testBrowse(activeFilter,type){
    let activeGradedStatus;

    if("isGraded" in activeFilter){
        activeGradedStatus=activeFilter["isGraded"];
        activeGradedStatus=JSON.stringify(activeGradedStatus);
    }
    else{
        activeGradedStatus=null;
    }

    dataContainer.innerHTML="";
    return $.ajax({
        url:"/teacher/"+type+"-test/browse/getData",
        type:"POST",
        data:{"gradedFilter":activeGradedStatus},
        success:function(response){
            dataContainer.innerHTML="";
            console.log(response);
            let testTable=createTestTable(response,type);
            dataContainer.appendChild(testTable);
        },
        error:function(){

        }
    })
}
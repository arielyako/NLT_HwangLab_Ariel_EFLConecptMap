function createStatusCard(studentStatus){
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
    if(studentStatus['preTestDone']){
        icon=`<i class="bi bi-check-circle-fill"></i>`
        doneStatusSpan.classList.remove("text-danger");
        doneStatusSpan.classList.add("text-success");
        doneStatusSpan.title="submitted";
    }
    doneStatusSpan.innerHTML=icon;

    let resetButton=document.createElement("button");
    resetButton.innerHTML=`reset`;
    resetButton.className="btn-sm btn rounded-pill btn-danger ms-2 collapse";
    resetButton.disabled=!studentStatus['preTestDone'];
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
            url:"/teacher/pre-test/checkStatus/reset",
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

function getPreTestStatus(userGroups=null){
    console.log(userGroups);
    
    if(userGroups!==null){
        userGroups=JSON.stringify(userGroups)
    }

    dataContainer.innerHTML="";
    return $.ajax({
        url:"/teacher/pre-test/checkStatus/getStatus",
        type:"POST",
        data:{'userGroupFilter':userGroups},
        success:function(response){
            
            let cardContainer=document.createElement("div");
            cardContainer.className="row";
            for(studentStatus of response["studentStatus"]){
                cardContainer.appendChild(createStatusCard(studentStatus));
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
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

    card.appendChild(usernameSpan);
    card.appendChild(realNameSpan);
    card.appendChild(doneStatusSpan);

    return card;
}

function getPreTestStatus(userGroups=null){
    console.log(userGroups);
    
    if(userGroups!==null){
        userGroups=JSON.stringify(userGroups)
    }

    dataContainer.innerHTML="";
    $.ajax({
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
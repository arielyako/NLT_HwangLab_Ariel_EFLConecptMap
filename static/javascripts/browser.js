var statusIcon={
    "working":{"color":"#66CCFF","icon":"bi-pencil-fill"},
    "finalized":{"color":"#996699","icon":"bi-check-lg"},
    "mapped":{"color":"#FFCC33","icon":"bi-diagram-2-fill"},
    "revision_working":{"color":"#0066CC","icon":"bi-journal-richtext"},
    "revision_finalized":{"color":"#00CC66","icon":"bi-check2-all"}
}

var urlLocations={
    "/writingActivity1/browse":{
        dataSourceRoute:"/writingActivity1/browse/getData",
        nextClickURL:"/writingActivity1/load",
        allowAddNew:true,
        URLForNew:"/writingActivity1/new",
        clickType:"redirect_noMapped",
        browserFunction:browseEssays
    },
    "/conceptMapInteractionAI/browse":{
        dataSourceRoute:"/conceptMapInteractionAI/browse/getData",
        nextClickURL:"/conceptMapInteractionAI/load",
        allowAddNew:false,
        clickType:"redirect_all",
        browserFunction:browseEssays
    },
    "/essayRevision/browse":{
        dataSourceRoute:"/essayRevision/getBrowseData",
        nextClickURL:"/essayRevision/loadToSession",
        allowAddNew:true,
        URLForNew:"/essayRevision/new",
        clickType:"redirect_noMapped",
        browserFunction:browseEssays
    },
    "/essayRevision":{
        dataSourceRoute:"/essayRevision/getBrowseData",
        nextClickURL:"",
        allowAddNew:false,
        clickType:"option",
        browserFunction:browseEssays
    }

};

function createNewEssayCard(urlForNew){
    var outerDiv = document.createElement("div");
    outerDiv.className = "col-xl-3 col-lg-4 col-md-6 col-sm-12";
    // Create a new div element
    var newDiv = document.createElement('div');
    newDiv.className = 'card add-essay clickable-card h-100 rounded-4';

    // Create the inner div
    var innerDiv = document.createElement('div');
    innerDiv.className = 'card-body add-essay';

    // Create the i element
    var iElement = document.createElement('i');
    iElement.className = 'bi bi-file-richtext highlight-content';

    // Append '+' as a text node to the i element
    var textNode = document.createTextNode('+');
    iElement.appendChild(textNode);

    // Append the i element to the inner div
    innerDiv.appendChild(iElement);

    // Append the inner div to the new div
    newDiv.appendChild(innerDiv);

    // Append the new div to the parent element
    outerDiv.appendChild(newDiv);

    outerDiv.addEventListener("click",function(){
        $.ajax({
            url:urlForNew,
            type:"GET",
            success:function(response){
                window.location.replace(response);
            },
            error:function(){

            }
        })
    })

    return outerDiv

}

function baseEssayCard(essayID,title,content,photoDirectory,essayStatus,lastModified){
    // Create card div
    var cardDiv = document.createElement("div");
    cardDiv.className = "card clickable-card p-0 rounded-md-4";
    cardDiv.title = title;

    // Create img
    var img = document.createElement("img");
    img.className = "card-img-top essay-cover rounded-md-4 rounded-bottom-0";
    img.src = photoDirectory;
    img.alt = "Card image cap";

    // Create overlay div
    var overlayDiv = document.createElement("div");
    overlayDiv.className = "card-img-overlay";

    // Create span
    var span = document.createElement("span");
    span.className = "shadow badge text-white rounded-circle d-flex align-items-center justify-content-center";
    span.style.backgroundColor=statusIcon[essayStatus]["color"];
    span.style.width = "30px";  // Set the width
    span.style.height = span.style.width;  // Set the height
    var icon=document.createElement("i");
    icon.classList.add("bi"); icon.classList.add(statusIcon[essayStatus]["icon"]);
    span.appendChild(icon);
    span.title="working";

    // Append span to overlay div
    overlayDiv.appendChild(span);

    // Create body div
    var bodyDiv = document.createElement("div");
    bodyDiv.className = "card-body";

    // Create h4
    var h4 = document.createElement("h4");
    h4.className = "card-title text-truncate";
    if(title!==null && title.trim()!==""){
        h4.textContent = title;
    }
    else{
        h4.textContent = "No Title Yet";
        h4.classList.add("text-secondary");
    }

    // Create p
    var p = document.createElement("p");
    p.className = "card-text text-truncate";
    if(content!==null&&content.trim()!==""){
        p.textContent = content;
    }
    else{
        p.textContent = "No content yet";
        p.classList.add("text-secondary");
    }

    // Append h4 and p to body div
    bodyDiv.appendChild(h4);
    bodyDiv.appendChild(p);

    // Create footer div
    var footerDiv = document.createElement("div");
    footerDiv.className = "card-footer text-muted";
    footerDiv.textContent = "Last edited: "+lastModified;

    // Append img, overlayDiv, bodyDiv, and footerDiv to cardDiv
    cardDiv.appendChild(img);
    cardDiv.appendChild(overlayDiv);
    cardDiv.appendChild(bodyDiv);
    cardDiv.appendChild(footerDiv);

    return cardDiv
}

function createEssayCard(essayID,title,content,photoDirectory,essayStatus,lastModified){
    var outerDiv = document.createElement("div");
    outerDiv.className = "col-xl-3 col-lg-4 col-md-6 col-sm-12";

    var cardDiv=baseEssayCard(essayID,title,content,photoDirectory,essayStatus,lastModified);
    outerDiv.appendChild(cardDiv);

    return outerDiv
}

function createEssayCardOption(essayID,title,content,photoDirectory,essayStatus,lastModified,inputName,checkedStat){
    let label=document.createElement("label");
    let input=document.createElement("input");
    label.className="col-xl-3 col-lg-4 col-md-6 col-sm-12";

    input.type="radio";
    input.className="radioImage";
    input.name=inputName;
    input.value=essayID;
    input.checked=checkedStat;

    var cardDiv=baseEssayCard(essayID,title,content,photoDirectory,essayStatus,lastModified);
    label.appendChild(input);
    label.appendChild(cardDiv);
    return label
}

function renderEssayList(browserContainer,urlLocation,response){
    if(urlLocations[urlLocation]["allowAddNew"]){
        browserContainer.appendChild(createNewEssayCard(urlLocations[urlLocation]["URLForNew"]));
    }
    var clickType=urlLocations[urlLocation]["clickType"];

    for(let essay of response){
        let essayID=essay["essayID"];
        let title=essay["essayTitle"];
        let content=essay["essayContent"];
        let photoDirectory=essay["photoDirectory"];
        let essayStatus=essay["essayStatus"];
        let lastModified=essay["lastModified"];
        

        let essayCard=createEssayCard(
            essayID=essayID,
            title=title,
            content=content,
            photoDirectory=photoDirectory,
            essayStatus=essayStatus,
            lastModified=lastModified
        );

        if(clickType=="redirect_noMapped"){
            essayCard.addEventListener("click",function(){
                if(essayStatus=="mapped"){
                    notify("you can't modify mapped essay. If you want to see your essay content, please go to concept map activity");
                }
                else{
                    $.ajax({
                        url:urlLocations[urlLocation]["nextClickURL"],
                        type:"POST",
                        data:{"essayID":essayID},
                        success:function(response){
                            window.location.replace(response);
                        },
                        error:function(){
    
                        }
                    });
                }
            });
        }
        else if(clickType=="redirect_all"){
            essayCard.addEventListener("click",function(){
                $.ajax({
                    url:urlLocations[urlLocation]["nextClickURL"],
                    type:"POST",
                    data:{"essayID":essayID},
                    success:function(response){
                        window.location.replace(response);
                    },
                    error:function(){
    
                    }
                });
            })
        }
        else{
            console.log("huh");
        }

        browserContainer.appendChild(essayCard);
    }
}

function renderEmptyBrowser(browserContainer,urlLocation){
    var div=document.createElement("div");
    var img=document.createElement("img");
    div.className="col-12 d-flex flex-column justify-content-center align-items-center bg-body rounded-4 py-5"
    div.style.minHeight="20vh";
    var p=document.createElement('p');
    p.textContent="Nothing to see here...";
    p.className="fs-1"

    img.src="https://s3.getstickerpack.com/storage/uploads/sticker-pack/blue-archive-2/sticker_21.png?cd95937b291e96521631f2cf54548f40&d=200x200";
    img.style.width="300px";
    img.style.height="auto";
    div.appendChild(img);
    div.appendChild(p);
    

    


    if(urlLocations[urlLocation]["allowAddNew"]){
        let p2=document.createElement("p");
        p2.className="fs-2"
        let urlForNew=urlLocations[urlLocation]["URLForNew"];
        let newButton=document.createElement("button");
        newButton.className="btn btn-primary-invis fs-2";
        newButton.textContent="click here";

        p2.appendChild(newButton);

        let span= document.createElement("span")
        span.innerText="to add new"
        span.className="p-2"
        p2.appendChild(span)
        newButton.addEventListener("click",function(){
            $.ajax({
                url:urlForNew,
                type:"GET",
                success:function(response){
                    window.location.replace(response);
                },
                error:function(){
    
                }
            })
        });
        div.appendChild(p2);
    }

    browserContainer.appendChild(div);
}

function browseEssays(urlLocation){
    var browserContainer=document.getElementById("browserContainer");
    browserContainer.innerHTML="";
    $.ajax({
        url:urlLocations[urlLocation]["dataSourceRoute"],
        type:"GET",
        success:function(response){
            console.log(response)
            if(response.length>0 && response!==null){
                renderEssayList(browserContainer,urlLocation,response);
            }
            else{
                renderEmptyBrowser(browserContainer,urlLocation);
            }
        },
        error:function(){
            
        }
    });
}

function browse(urlLocation){
    urlLocations[urlLocation]["browserFunction"](urlLocation);
}

// function browseEssayOption(container,buttonID,inputName,selectedEssayDraftID,routeSourceData,selectFunction){
function browseEssayOption(container,inputName,selectedEssayDraftID,routeSourceData){
    var browserContainer=document.getElementById(container);
    // var selectButton=document.getElementById(buttonID);
    browserContainer.innerHTML="";
    var essayCards={};
    return new Promise((resolve,reject)=>{ 
        $.ajax({
            url:routeSourceData,
            type:"GET",
            success:function(response){
                for(let essay of response){
                    let essayID=essay["essayID"];
                    let title=essay["essayTitle"];
                    let content=essay["essayContent"];
                    let photoDirectory=essay["photoDirectory"];
                    let essayStatus=essay["essayStatus"];
                    let lastModified=essay["lastModified"];
                    let checkedStat=false;

                    if(essayID==selectedEssayDraftID){
                        checkedStat=true;
                    }
                    
                    let essayCard=createEssayCardOption(
                        essayID=essayID,
                        title=title,
                        content=content,
                        photoDirectory=photoDirectory,
                        essayStatus=essayStatus,
                        lastModified=lastModified,
                        inputName=inputName,
                        checkedStat=checkedStat
                    );

                    // essayCard.addEventListener("change",function(){
                    //     if(essayID==selectedEssayDraftID){
                    //         selectButton.disabled=true;
                    //     }
                    //     else{
                    //         selectButton.disabled=false;
                    //     }
                        
                    // });

                    browserContainer.appendChild(essayCard);
                    essayCards[essayID]=essayCard;
                }
                resolve(essayCards);
                // selectButton.addEventListener("click",function(){
                //     selectFunction(this).then(newEssayID=>{
                //         selectedEssayDraftID=newEssayID
                //         selectButton.disabled=true;
                //     });

                // });
            },
            error:function(){
                reject();
            }
        });
    });
}
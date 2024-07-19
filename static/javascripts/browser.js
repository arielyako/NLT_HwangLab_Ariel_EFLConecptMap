var statusIcon={
    "working":{"color":"#66CCFF","icon":"bi-pencil-fill","name":"working"},
    "finalized":{"color":"#996699","icon":"bi-check-lg","name":"finalized"},
    "mapped":{"color":"#FFCC33","icon":"bi-diagram-2-fill","name":"ongoing concept map activity"},
    "revision_working":{"color":"#0066CC","icon":"bi-journal-richtext","name":"working"},
    "revision_finalized":{"color":"#00CC66","icon":"bi-check2-all","name":"finalized"}
}

var globalResponse=null;

// var urlLocations={
//     "/writingActivity1/browse":{
//         dataSourceRoute:"/writingActivity1/browse/getData",
//         allowAddNew:true,
//         URLForNew:"/writingActivity1/new",
//         clickType:"redirect_noMapped",
//         browserFunction:browseEssays
//     },
//     "/conceptMapInteractionAI/browse":{
//         dataSourceRoute:"/conceptMapInteractionAI/browse/getData",
//         allowAddNew:false,
//         clickType:"redirect_all",
//         browserFunction:browseEssays
//     },
//     "/essayRevision/browse":{
//         dataSourceRoute:"/essayRevision/getBrowseData",
//         allowAddNew:true,
//         URLForNew:"/essayRevision/new",
//         clickType:"redirect_noMapped",
//         browserFunction:browseEssays
//     },
//     "/friendEssay/browse":{
//         dataSourceRoute:"/friendEssay/getBrowseData",
//         nextClickURL:"",
//         allowAddNew:false,
//         clickType:"option",
//         browserFunction:browseEssays
//     }

// };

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

function baseEssayCard(essay){
    let essayID=essay["essayID"];
    let title=essay["essayTitle"];
    let content=essay["essayContent"];
    let photoDirectory=essay["photoDirectory"];
    let essayStatus=essay["essayStatus"];
    let lastModified=essay["lastModified"];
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
    span.title=statusIcon[essayStatus]["name"];

    // Append span to overlay div
    overlayDiv.appendChild(span);

    // Create body div
    var bodyDiv = document.createElement("div");
    bodyDiv.className = "card-body";

    // Create h4
    var h4 = document.createElement("h5");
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

function basePeerEssayCard(essay){
    let essayID=essay["essayID"];
    let title=essay["essayTitle"];
    let author=essay["author"];
    let content=essay["essayContent"];
    let photoDirectory=essay["photoDirectory"];
    let essayStatus=essay["essayStatus"];
    let viewCount=essay["viewCount"]
    let lastModified=essay["lastModified"];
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
    overlayDiv.className = "card-img-overlay d-flex align-items-start pt-2          ";

    // Create span
    var span = document.createElement("span");
    span.className = "shadow badge text-white rounded-circle d-flex align-items-center justify-content-center";
    span.style.backgroundColor=statusIcon[essayStatus]["color"];
    span.style.width = "30px";  // Set the width
    span.style.height = span.style.width;  // Set the height
    var icon=document.createElement("i");
    icon.classList.add("bi"); icon.classList.add(statusIcon[essayStatus]["icon"]);
    span.appendChild(icon);

    var span2 = document.createElement("span");
    span2.className = "shadow rounded-pill bg-body py-1 px-3 ms-1";
    span2.innerHTML=`<i class="bi bi-eye-fill"></i> `+viewCount;
    span.title=statusIcon[essayStatus]["name"];
    span2.title="number of view(s): "+viewCount;

    // Append span to overlay div
    overlayDiv.appendChild(span);
    overlayDiv.appendChild(span2);

    // Create body div
    var bodyDiv = document.createElement("div");
    bodyDiv.className = "card-body";

    // Create h4
    var h4 = document.createElement("h5");
    h4.className = "card-title text-truncate";
    if(title!==null && title.trim()!==""){
        h4.textContent = title;
    }
    else{
        h4.textContent = "No Title Yet";
        h4.classList.add("text-secondary");
    }

    //create peer info div
    var peerInfo=document.createElement("div");
    var authorLabelSpan=document.createElement("span");
    authorLabelSpan.innerHTML=`<i class="bi bi-person-circle"></i> author`;
    authorLabelSpan.className="text-secondary";
    var authorComponent=document.createElement("p");
    authorComponent.innerText=author;

    peerInfo.appendChild(authorLabelSpan);
    peerInfo.appendChild(authorComponent);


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

    var contentLabelSpan=document.createElement("span");
    contentLabelSpan.innerText="content";
    contentLabelSpan.className="text-secondary";

    // Append h4 and p to body div
    bodyDiv.appendChild(h4);
    bodyDiv.append(peerInfo);
    bodyDiv.appendChild(contentLabelSpan);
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

function createEssayCard(essay){
    var outerDiv = document.createElement("div");
    outerDiv.className = "col-xl-3 col-lg-4 col-md-6 col-sm-12";

    var cardDiv=baseEssayCard(essay);
    //var cardDiv=basePeerEssayCard(essayID,"username",title,content,photoDirectory,essayStatus,10,lastModified);
    outerDiv.appendChild(cardDiv);

    return outerDiv
}

function createSearchBar(allowAddNew,filters,renderFunction){
    var browserContainer=document.getElementById("browserContainer");
    var searchDiv=document.createElement("div");
    searchDiv.className="row mb-5 mx-3 mx-md-0 d-flex justify-content-end";
    var searchColDiv=document.createElement("div");
    searchColDiv.className="col-md-8 col";
    var inputGroupDiv=document.createElement("div");
    inputGroupDiv.className="input-group"


    var input=document.createElement("input");
    input.className="form-control rounded-pill rounded-start-0";
    input.placeholder="search here..."
    input.setAttribute("aria-describedby","searchIcon")
    span=document.createElement("span");
    span.className="input-group-text rounded-pill rounded-end-0"
    span.innerText="test";

    inputGroupDiv.append(span);
    inputGroupDiv.append(input);
    searchColDiv.append(inputGroupDiv);
    searchDiv.append(searchColDiv);
    browserContainer.parentElement.insertBefore(searchDiv,browserContainer);

    input.addEventListener("input",function(){
        var searchResult=[];

        if(input.value.length>=3){
            for(item of globalResponse["items"]){
                for(ftr of filters){
                    if(item[ftr]!==null&&item[ftr].toLowerCase().includes(input.value.toLowerCase())){
                        searchResult.push(item);
                        break;
                    }
                }
            }
            browserContainer.innerHTML="";
            if(searchResult.length>0){
                // renderEssayList(browserContainer,searchResult,globalResponse["restriction"],globalResponse["allowAddNew"]);
                renderFunction.params[1]=searchResult;
                renderFunction.func.apply(null, renderFunction.params);
            }
            else{
                renderEmptyBrowser(browserContainer,allowAddNew);
            }
        }

        else if(input.value!==null){
            browserContainer.innerHTML="";
            // renderEssayList(browserContainer,globalResponse["items"],globalResponse["restriction"],globalResponse["allowAddNew"]);
            renderFunction.params[1]=globalResponse["items"];
            renderFunction.func.apply(null, renderFunction.params);
        }
        
    })
}

function createEssayCardOption(essay,inputName,checkedStat){
    let label=document.createElement("label");
    let input=document.createElement("input");
    label.className="col-xl-3 col-lg-4 col-md-6 col-sm-12";

    input.type="radio";
    input.className="radioImage";
    input.name=inputName;
    input.value=essay["essayID"];
    input.checked=checkedStat;

    var cardDiv=baseEssayCard(essay);
    label.appendChild(input);
    label.appendChild(cardDiv);
    return label
}

function createEssayLink(cardData,url=null,specialURL=null){
    

    var a = document.createElement("a");
    a.className = "col-xl-3 col-lg-4 col-md-6 col-sm-12";

    if(url==null){
        var path = window.location.pathname;
        var pathSegments = path.split('/'); 

        if (pathSegments[pathSegments.length - 1] !== "") {
            pathSegments.pop();
        }

        var mainPath = pathSegments.join('/');
        a.href=mainPath+"/"+cardData["essayID"];
    }
    else{
        a.href=url+"/"+cardData["essayID"];
    }

    if(specialURL){
        a.href=specialURL;
    }
    
    var cardDiv=basePeerEssayCard(cardData);
    a.appendChild(cardDiv);
    return a
}

function renderEssayList(browserContainer,items,restrictions,allowAddNew){
    var path = window.location.pathname;
    var pathSegments = path.split('/'); 

    if (pathSegments[pathSegments.length - 1] !== "") {
        pathSegments.pop();
    }

    var mainPath = pathSegments.join('/');

    if(allowAddNew){
        browserContainer.appendChild(createNewEssayCard(mainPath+"/new"));
    }

    for(let essay of items){
        
        let essayCard=createEssayCard(essay);
        essayCard.addEventListener("click",function(){
            if(restrictions==null || !restrictions.includes(essay["essayStatus"])){
                $.ajax({
                    url:mainPath+"/load",
                    type:"POST",
                    data:{"essayID":essay["essayID"]},
                    success:function(response){
                        window.location.replace(response);
                    },
                    error:function(){

                    }
                });
            }
            else{
                notify("haha")
            }
        });

        browserContainer.appendChild(essayCard);
    }
}


function renderEmptyBrowser(browserContainer,allowAdNew){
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

    var path = window.location.pathname;
    var pathSegments = path.split('/'); 

    if (pathSegments[pathSegments.length - 1] !== "") {
        pathSegments.pop();
    }

    var mainPath = pathSegments.join('/');
    
    if(allowAdNew){
        let p2=document.createElement("p");
        p2.className="fs-2"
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
                url:mainPath+"/new",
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

function renderPeerEssayList(browserContainer,items){
    for(let essay of items){
        let essayCard=createEssayLink(essay);
        browserContainer.appendChild(essayCard);
    }
}

function browse(){
    var browserContainer=document.getElementById("browserContainer");
    browserContainer.innerHTML="";
    $.ajax({
        url:window.location.pathname+"/getData",
        type:"GET",
        success:function(response){
            globalResponse=response;
            if(response["items"].length>0 && response["items"]!==null){
                if("filters" in response){
                    var filters=response["filters"]
                }
                else{
                    var filters=["essayTitle"]
                }

                var renderFunction;
                if("cardType" in response){
                    renderFunction = {
                        func: renderPeerEssayList,
                        params: [browserContainer, response["items"]]
                    };
                }
                else{
                    renderFunction = {
                        func: renderEssayList,
                        params: [browserContainer, response["items"], response["restrictions"], response["allowAddNew"]]
                    };
                }
                createSearchBar(response["allowAddNew"], filters, renderFunction);
                renderFunction.func.apply(null, renderFunction.params);
            }
            else{
                renderEmptyBrowser(browserContainer,response["allowAddNew"]);
            }
        },
        error:function(){
            
        }
    });
}


function browsePeerEssay(){


}

// function browse(urlLocation){
//     urlLocations[urlLocation]["browserFunction"](urlLocation);
// }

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
                    if(essay["essayID"]==selectedEssayDraftID){
                        var checkedStat=true;
                    }
                    
                    let essayCard=createEssayCardOption(essay,inputName,checkedStat);

                    // essayCard.addEventListener("change",function(){
                    //     if(essayID==selectedEssayDraftID){
                    //         selectButton.disabled=true;
                    //     }
                    //     else{
                    //         selectButton.disabled=false;
                    //     }
                        
                    // });

                    browserContainer.appendChild(essayCard);
                    essayCards[essay["essayID"]]=essayCard;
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

function browseRecommendedPeerEssay(container){
    var browserContainer=document.getElementById(container);
    $.ajax({
        url:"/friendEssay/browse/getData",
        type:"POST",
        data:{"topRecommendation":true},
        success:function(response){
            browserContainer.innerHTML="";
            var items=response["items"];
            var limit=response["limit"];
            //to test empty browser, uncomment the line below
            // items=[];
            if(items.length>0){
                items.forEach((essay, index) => {
                    console.log("The index of the current essay is: " + index);
                    if(index==limit-1){
                        let essayCard = createEssayLink(essay,url=null,specialURL="/friendEssay/browse");
                        let blurOverlayer=document.createElement("div");
                        blurOverlayer.className="blur-overlay rounded-4 d-flex align-items-center justify-content-center primary-gradient-bg";
                        blurOverlayer.innerHTML=`<span class="text-white fs-5">see more...</span>`;
                        essayCard.childNodes[0].appendChild(blurOverlayer);
                        essayCard.title="see more...";
                        browserContainer.appendChild(essayCard);
                    }
                    else{
                        let essayCard = createEssayLink(essay,url="/friendEssay");
                        browserContainer.appendChild(essayCard);
                    }
                });
            }
            else{
                renderEmptyBrowser(browserContainer,false);
            }
            
        },
        error:function(){

        }
    })
}
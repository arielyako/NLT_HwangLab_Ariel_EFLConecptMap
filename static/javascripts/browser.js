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

function createNewEssayCard(loadingMessage){
    var outerDiv = document.createElement("div");
    outerDiv.className = "col-xl-3 col-lg-4 col-md-6 col-sm-12 d-none d-md-block";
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
        itemClickAction("new",null,loadingMessage);
    });

    //create button for smaller breakpoints

    var addButton=document.createElement("button");
    addButton.className="d-md-none position-fixed bottom-0 start-50 translate-middle-x btn btn-primary mb-3 mx-auto shadow";
    addButton.innerHTML=`<i class="bi bi-plus-square-dotted"></i> new`;

    addButton.addEventListener("click",function(){
        itemClickAction("new",null,loadingMessage);
    })

    document.body.appendChild(addButton);

    return outerDiv

}

function baseAlbum(album){
    let albumID=album["albumID"];
    let albumName=album["albumName"];
    let dateCreated=album["dateCreated"];
    let photoDirectory=album["photoDirectory"];

    let buttonReplacement=document.createElement("div");
    buttonReplacement.className="card border-2 rounded-md-4 radioReplacement h-100";
    let image=document.createElement("img");
    image.className="card-img cover-img rounded-md-4";
    image.src=photoDirectory;
    image.loading="lazy";
    let imageOverlay=document.createElement("div");
    imageOverlay.className="card-img-overlay overlay-selected d-flex align-items-end rounded-md-4";
    let albumTextContainer=document.createElement("div");
    let title=document.createElement("h5");
    title.className="text-white overflow-hidden";
    title.style.maxHeight="2.7lh";
    title.style.textOverflow="ellipsis";
    title.innerText=albumName;
    let dateText=document.createElement("p");
    dateText.className="text-white opacity-75 m-0";
    dateText.innerText=dateCreated;

    albumTextContainer.appendChild(title);

    albumTextContainer.appendChild(dateText);
    imageOverlay.appendChild(albumTextContainer);
    // imageOverlay.appendChild(title);
    // imageOverlay.appendChild(dateText);
    buttonReplacement.appendChild(image);
    buttonReplacement.appendChild(imageOverlay);
    buttonReplacement.title=albumName;

    return buttonReplacement;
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
    img.alt = "essay cover";
    img.loading="lazy";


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
    h4.className = "card-title fade-overflow overflow-hidden position-relative mb-2";
    h4.style.height="2.7lh";
    if(title!==null && title.trim()!==""){
        h4.textContent = title;
    }
    else{
        h4.textContent = "No Title Yet";
        h4.classList.add("text-secondary");
    }

    // Create p
    var p = document.createElement("p");
    p.className = "card-text fade-overflow overflow-hidden position-relative ";
    p.style.height="2.7lh";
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
    img.alt = "Essay Cover";
    img.loading="lazy";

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
    h4.className = "card-title  fade-overflow overflow-hidden position-relative";
    h4.style.height="2.7lh";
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
    authorComponent.className="fade-overflow overflow-hidden";
    authorComponent.style.height="1.7lh";
    authorComponent.innerText=author;

    peerInfo.appendChild(authorLabelSpan);
    peerInfo.appendChild(authorComponent);


    // Create p
    var p = document.createElement("p");
    p.className = "card-text fade-overflow overflow-hidden position-relative";
    p.style.height="2.7lh";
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

function createAlbumCard(album){
    var outerDiv = document.createElement("div");
    outerDiv.className = "col-xl-3 col-lg-4 col-md-6 col-sm-12 radioReplacement rounded-md-4";
    outerDiv.style.height="300px";
    outerDiv.style.cursor="pointer";

    var cardDiv=baseAlbum(album);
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
    span.className="input-group-text rounded-pill rounded-end-0 px-4"
    span.innerHTML=`<i class="bi bi-search"></i>`;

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
    var loadingMessage={
        1:"loading essay",
        2:"this might take a while. Please be patient"
    }

    var path = window.location.pathname;
    var pathSegments = path.split('/'); 

    if (pathSegments[pathSegments.length - 1] !== "") {
        pathSegments.pop();
    }

    var mainPath = pathSegments.join('/');

    if(allowAddNew){
        browserContainer.appendChild(createNewEssayCard(loadingMessage));
    }

    for(let essay of items){
        
        let essayCard=createEssayCard(essay);
        essayCard.addEventListener("click",function(){
            if(restrictions==null || !restrictions.includes(essay["essayStatus"])){
                let dataToFlask={"essayID":essay["essayID"]};
                itemClickAction("load",dataToFlask,loadingMessage);
            }
            else{
                notify("Restricted action. Maybe you should access this in other activities.");
            }
        });

        browserContainer.appendChild(essayCard);
    }
}

function renderAlbumList(browserContainer,items,restrictions,allowAddNew){
    var loadingMessage={
        1:"loading AI model",
        2:"this might take a while. Please be patient"
    }

    if(allowAddNew){
        browserContainer.appendChild(createNewEssayCard(loadingMessage));
    }

    for(let album of items){
        
        let albumCard=createAlbumCard(album);
        albumCard.addEventListener("click",function(){
            
            if(restrictions==null){
                let dataToFlask={"albumID":album["albumID"]}
                
                itemClickAction("load",dataToFlask,loadingMessage);
            }
            else{
                notify("Restricted action. Maybe you should access this in other activities.");
            }
        });

        browserContainer.appendChild(albumCard);
    }
}

function itemClickAction(actionType,dataToFlask,loadingMessage){
    //search the main path
    var path = window.location.pathname;
    var pathSegments = path.split('/'); 

    if (pathSegments[pathSegments.length - 1] !== "") {
        pathSegments.pop();
    }

    var mainPath = pathSegments.join('/');

    var loadingModal=createLoadingModal(loadingMessage);
    document.body.append(loadingModal);

    var APIMethod={
        "new":"GET",
        "load":"POST"
    }

    var bsLoadingModal = new bootstrap.Modal(loadingModal);
    $(loadingModal).on('shown.bs.modal', function(e) {
        $.ajax({
            url: mainPath + "/" + actionType,
            type: APIMethod[actionType],
            data: dataToFlask,
            success: function(response) {
                bsLoadingModal.hide();
                $(loadingModal).on('hidden.bs.modal', function(e) {
                    loadingModal.remove();
                    notify("loading successful, redirecting now...");
                    setTimeout(function() {
                        window.location.assign(response);
                    }, 10);
                });
            },
            error: function(jqXHR) {
                bsLoadingModal.hide();
                notify("can't load. Please contact the teacher: "+jqXHR.responseText)
            }
        });
    });
    bsLoadingModal.show();
}

function renderEmptyBrowser(browserContainer,allowAdNew,withError,jqXHR){
    let loadingMessage={1:"loading AI model", 2:"this might take a while. Please be patient"}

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
        span.innerText="to add new";
        span.className="p-2";
        p2.appendChild(span);
        newButton.addEventListener("click",function(){
            itemClickAction("new",null,loadingMessage);
        });
        div.appendChild(p2);
    }

    if(withError){
        let p3=document.createElement("p");
        p3.className="fs-6 fw-lighter text-danger";
        let errorMessage="error "+jqXHR.status+": "+jqXHR.responseText;
        p3.innerText=errorMessage;
        div.appendChild(p3);
    }

    browserContainer.appendChild(div);
}

// function renderPeerEssayList(browserContainer,items){
//     let batchNumber=1;

//     for(let index=0;index<=40;index++){
//         let essay=items[index];
//         let essayCard=createEssayLink(essay);
//         browserContainer.appendChild(essayCard);
//     }
// }
function renderPeerEssayList(browserContainer, items) {
    let batchNumber = 1;
    const batchSize = 12;

    function renderBatch() {
        // Remove the button container before rendering new items
        const buttonContainer = document.getElementById('buttonContainer');
        if (buttonContainer) {
            browserContainer.removeChild(buttonContainer);
        }

        const startIndex = (batchNumber - 1) * batchSize;
        const endIndex = batchNumber * batchSize;
        for (let index = startIndex; index < endIndex && index < items.length; index++) {
            let essay = items[index];
            let essayCard = createEssayLink(essay);
            if (essayCard instanceof Node) {
                browserContainer.appendChild(essayCard);
            } else {
                console.error('createEssayLink did not return a valid DOM node:', essayCard);
            }
        }
        batchNumber++;

        // Re-append the button container if there are more items to load
        if (startIndex + batchSize < items.length) {
            browserContainer.appendChild(createButtonContainer());
        } else {
            console.log('No more items to load.');
        }
    }

    // Create the button container with the "Load More" button
    function createButtonContainer() {
        const buttonContainer = document.createElement('div');
        buttonContainer.id = 'buttonContainer';
        buttonContainer.className = 'row d-flex align-items-center justify-content-center p-3 mt-3';

        const loadMoreButton = document.createElement('button');
        loadMoreButton.id = 'loadMoreButton';
        loadMoreButton.className='btn btn-secondary opacity-50 w-auto px-5'
        loadMoreButton.textContent = 'Load More';
        loadMoreButton.addEventListener('click', renderBatch);

        buttonContainer.appendChild(loadMoreButton);
        return buttonContainer;
    }

    // Initial render
    renderBatch();
}




function browse(){
    var browserContainer=document.getElementById("browserContainer");
    
    $.ajax({
        url:window.location.pathname+"/getData",
        type:"GET",
        success:function(response){
            browserContainer.innerHTML="";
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
                    switch(response["cardType"]){
                        case "link":
                            renderFunction = {
                                func: renderPeerEssayList,
                                params: [browserContainer, response["items"]]
                            };
                            break;
                        
                        case "album":
                            renderFunction = {
                                func: renderAlbumList,
                                params: [browserContainer, response["items"],response["restrictions"],response["allowAddNew"]]
                            };
                            break;
                    }
                    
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
        error:function(jqXHR){
            browserContainer.innerHTML="";
            notify("failed to retreive data: "+jqXHR.responseText,"bg-danger text-white");
            renderEmptyBrowser(browserContainer,false,withError=true,jqXHR);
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
                    let checkedStat=false;
                    if(essay["essayID"]===selectedEssayDraftID){
                        checkedStat=true;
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
                    if(index==limit-1){
                        let essayCard = createEssayLink(essay,url=null,specialURL="/friendEssay/browse");
                        let blurOverlayer=document.createElement("div");
                        blurOverlayer.className="blur-overlay rounded-md-4 d-flex align-items-center justify-content-center primary-gradient-bg";
                        blurOverlayer.innerHTML=`<span class="text-white fs-5">see more...</span>`;
                        essayCard.childNodes[0].appendChild(blurOverlayer);
                        essayCard.childNodes[0].title="see more...";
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
        error:function(jqXHR){
            browserContainer.innerHTML="";
            renderEmptyBrowser(browserContainer,false,withError=true,jqXHR);
        }
    })
}

function createLoadingModal(loadingMessage) {
    // Create the main modal div
    var modalDiv = document.createElement("div");
    modalDiv.className = "modal fade";
    modalDiv.id = "modelLoadingNotification";
    modalDiv.tabIndex = "-1";
    modalDiv.setAttribute("aria-labelledby", "exampleModalLabel");
    modalDiv.setAttribute("aria-hidden", "true");
    modalDiv.setAttribute("data-bs-backdrop", "static");
    modalDiv.setAttribute("data-bs-keyboard", "false");

    // Create the modal dialog div
    var dialogDiv = document.createElement("div");
    dialogDiv.className = "modal-dialog modal-dialog-centered";
    modalDiv.appendChild(dialogDiv);

    // Create the modal content div
    var contentDiv = document.createElement("div");
    contentDiv.className = "modal-content";
    dialogDiv.appendChild(contentDiv);

    // Create the modal body div
    var bodyDiv = document.createElement("div");
    bodyDiv.className = "modal-body d-flex flex-column justify-content-center align-items-center h-100 p-y-3";
    contentDiv.appendChild(bodyDiv);

    // Create the spinner div
    var spinnerDiv = document.createElement("div");
    spinnerDiv.className = "spinner-grow";
    spinnerDiv.role = "status";
    bodyDiv.appendChild(spinnerDiv);

    // Create the visually hidden span
    var span = document.createElement("span");
    span.className = "visually-hidden";
    span.innerText = "Loading...";
    spinnerDiv.appendChild(span);

    // Create the paragraph elements
    var p1 = document.createElement("p");
    p1.className = "fs-4";
    p1.innerText = loadingMessage[1];
    bodyDiv.appendChild(p1);

    var p2 = document.createElement("p");
    p2.className = "fs-6 text-body-secondary";
    p2.innerText = loadingMessage[2];
    bodyDiv.appendChild(p2);

    // Return the main modal div
    return modalDiv;
}
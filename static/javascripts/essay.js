var selectedAlbumID=null;

function loadTopicOption(){
    var sampleTopic={1:"food",2:"Indonesian Independence Day"};
    var sampleCurrentTopic=2;

    var topicList=sampleTopic;
    var currentTopic=sampleCurrentTopic;
    topicSelection=document.getElementById("topicSelection");
    for(let topicID in topicList){
        option=document.createElement("option");
        option.innerText=topicList[topicID];
        option.value=topicID;
        if(topicID==currentTopic){
            option.selected=true;
        }

        topicSelection.appendChild(option);
    }

    setTopic();
}

function setTopic(){
    topicSelection=document.getElementById("topicSelection");
    topicSelection.addEventListener("change",function(){
        var selectedTopic=this.value;
        console.log(selectedTopic);
        $.ajax({
            url:"/writingActivity1/selectTopic",
            type:"POST",
            data:{"selectedTopic":selectedTopic},
            success:function(){

            },
            error:function(){

            }

        })
    })
}
function saveEssay() {
    var saveButton = document.getElementById("saveButton");

    // Add a click event listener to the button
    saveButton.addEventListener("click", function(event) {
        saveEssayHandler();
    });

    document.addEventListener('keydown', e => {

        if (e.ctrlKey && e.key === 's') {
            // Prevent the Save dialog to open
            e.preventDefault();
            // Call the save handler
            saveEssayHandler();

        }
    });
}


// function saveEssayHandler(){
//     let popup=displayProcessing();

//     var essayContent = document.getElementById("essayContent");
//     var essayTitle = document.getElementById("essayTitle");

//             // Get the text inside the div
//     var essayContent = essayContent.innerHTML;
//     essayContent=essayContent.replace(/<div>/g, "\n")
//     essayContent=essayContent.replace(/<\/div>/g, "")
//     var essayTitle = essayTitle.textContent || essayTitle.innerText;

//     // essayContent.replace(/<div>/g, "\n");
//     // essayContent.replace(/<\/div>/g, "");
//             // Log the text to the console
//     console.log(essayContent);
//     $.ajax({ 
//         url: '/writingActivity1/save', 
//         type: 'POST', 
//         data: { 'essayContent': essayContent, 'essayTitle':essayTitle }, 
//         success: function() { 
//             displaySuccess(popup,"essay saved");
//         }, 
//         error: function(error) { 
//             displayFailed(popup,"Failed to save");
//         } 
//     });
     
// }
var saveCooldownState=false;

function saveEssayHandler(){
    if(saveCooldownState==false){
        saveCooldownState=true;
        // let popup=displayProcessing();
        var saveLoadingNotification=notify('<div class="spinner-border spinner-border-sm" role="status"> <span class="visually-hidden">Loading...</span> </div> saving...',background="bg-body-tertiary",autoHide=false);
        var saveButton = document.getElementById("saveButton");
        saveButton.disabled=true;

        var essayContent = document.getElementById("essayContent");
        var essayTitle = document.getElementById("essayTitle");

        essayContentCleaned=[];
        essayContent.childNodes.forEach(function(p){
            essayContentCleaned.push(p.textContent.trim());
        });

        console.log(essayContentCleaned.join("\n"));

        var essayTitle = essayTitle.textContent;

        $.ajax({ 
            url: '/writingActivity1/save', 
            type: 'POST', 
            data: { 'essayContent': essayContentCleaned.join("\n"), 'essayTitle':essayTitle}, 
            success: function() { 
                saveLoadingNotification.hide();
                notify("saved",background="bg-success");
                setTimeout(function () {
                    saveButton.disabled = false;
                    saveCooldownState = false;
                }, 5000);
            }, 
            error: function(jqXHR) { 
                notify("An error has occured. error: "+jqXHR.responseText,"text-bg-danger");
                saveLoadingNotification.hide();
                saveButton.disabled = false;
                saveCooldownState = false;
            } 
        });
    }
    else{
        notify("you can't save repeatedly");
    }
}


function finalizeEssay(){
    var finalizeButton = document.getElementById("finalizeButton");
    finalizeButton.addEventListener("click", function() {
        finalizeButton.disabled=true;
        notify('<div class="spinner-border spinner-border-sm" role="status"> <span class="visually-hidden">Loading...</span> </div> finalizing...')
        var essayContent = document.getElementById("essayContent");
        var essayTitle = document.getElementById("essayTitle");

        var essayContent = essayContent.innerHTML;
        essayContent=essayContent.replace(/<div>/g, "\n")
        essayContent=essayContent.replace(/<\/div>/g, "")
        var essayTitle = essayTitle.textContent || essayTitle.innerText;
        console.log(essayContent);
        $.ajax({ 
            url: '/writingActivity1/finalize', 
            type: 'POST', 
            data: { 'essayContent': essayContent, 'essayTitle':essayTitle }, 
            success: function() {
                document.getElementById('toastContainer').innerHTML="";
                notify("success, redirecting... ",background="bg-success");
                setTimeout(function () {
                    window.location.href = "/";
                }, 200);
            }, 
            error: function(error) { 
                notify("failed");
            } 
        });
    });
}

function addParagraph(placeholderP=false,paragraphContent=null){
    var p=document.createElement("p");
    p.setAttribute("contenteditable",true);
    p.className="m-0 mb-3"
    p.classList.add("essay-paragraph");

    if(placeholderP==true){
        p.setAttribute("placeholder","type here...")
    }

    p.textContent=paragraphContent;

    p.addEventListener("input",countWords);

    p.addEventListener("keydown",function(e){
        if(e.key==="Enter"){
            e.preventDefault();
            let nextP=addParagraph(placeholderP=false,paragraphContent=null);
            p.parentElement.appendChild(nextP);
            nextP.focus();
        }
    });

    return p
}

function loadEssay(){
    var essayWritingBody=document.getElementById("essayContent");
    var essayCover = document.getElementById('essayCover');
    var essayTitle=document.getElementById("essayTitle");
    return $.ajax({
        url:"writingActivity1/load/getData",
        type:"GET",
        success:function(response){
            console.log(response);

            //empty the body
            essayWritingBody.innerHTML="";
            essayWritingBody.contentEditable="plaintext-only";

            //change title
            let essayTitleText=response["essayTitle"];
            essayTitle.innerHTML="";
            essayTitle.contentEditable="plaintext-only";
            essayTitle.innerText=essayTitleText;

            //change the essay cover
            let essayContent=response["essayContent"];
            if(response["album"]!==null){
                let photoDirectory=response["album"]["coverPhoto"];
                essayCover.style.backgroundImage = 'linear-gradient(180deg,rgba(0, 0, 0, 0.32), rgba(0, 0, 0, 0.55)), url(' + photoDirectory + ')';
            }

            //change the paragraph contents
            if(essayContent!==null){
                essayContent=essayContent.split("\n");
                essayContent.forEach(function(paragraphContent){
                    paragraphContent=paragraphContent.trim();
                    if(paragraphContent!==null&&paragraphContent!==""){
                        essayWritingBody.appendChild(addParagraph(placeholderP=false,paragraphContent=paragraphContent));
                    }
                });
            }
            else{
                essayWritingBody.appendChild(addParagraph(placeholderP=true));
            }
            
            if(response["album"]!==null){
            //render photos in the window
                renderPhotos("photoViewingWindowBody",'photoViewingWindowLabel',response["album"]);
                selectedAlbumID=response["album"]["albumID"];
            }
            


            essayWritingBody.addEventListener("input",function(){
                if(essayWritingBody.innerHTML==null || essayWritingBody.innerHTML==""){
                    essayWritingBody.appendChild(addParagraph(placeholderP=true));
                }
            });
        },
        error:function(){

        }
    })
}

function clearEssay(){
    var clearButton = document.getElementById("clearButton");
    clearButton.addEventListener("click", function() {
        let popup=displayProcessing();
        document.getElementById("essayContent").innerHTML="";
        document.getElementById("essayTitle").innerHTML="";
        displaySuccess(popup,"essay cleared");
    });
}


function countWords() {
    var allWords=0;
    var textContainer = document.getElementById('essayContent');
    var paragraphs=textContainer.childNodes;
    
    let count=0;
    for(let paragraph of paragraphs){
        console.log(paragraph);
        let text=paragraph.innerText;
        let words = text.trim().split(" ");
        let nonEmptyWords = words.filter(function(str) { return str != "" });
        count = nonEmptyWords.length;
        allWords=allWords+count;
    }

    document.getElementById('wordCount').innerHTML = allWords;
}

function selectAlbum(){
    var selectButton=document.getElementById("selectAlbum");
    var preFinalizeButton=document.getElementById("preFinalizeButton");
    var essayCover=document.getElementById("essayCover")
    var albumSelectWindow=$("#albumSelectWindow");
    var photoViewingWindowButton=document.getElementById("photoViewingWindowButton")
    selectButton.addEventListener("click",function(event){
        var albumID = document.querySelector('input[name="album"]:checked').value;
        selectButton.disabled=true;
        selectButton.innerHTML=`<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>`;
        $.ajax({
            url:'/writingActivity1/selectAlbum',
            type: 'POST',
            data: {'selectedAlbumID':albumID},
            success: function(FlaskResponse){
                albumSelectWindow.modal('hide');
                // selectButton.disabled=false;
                selectButton.innerHTML="Select";
                preFinalizeButton.disabled=false;
                photoViewingWindowButton.classList.remove("disabled");
                let newCoverPhoto=FlaskResponse['newCoverPhoto']
                essayCover.style.background="linear-gradient(180deg,rgba(0, 0, 0, 0.32), rgba(0, 0, 0, 0.55)), url("+newCoverPhoto+")";
                essayCover.style.backgroundSize = "cover";
                essayCover.style.backgroundRepeat = "no-repeat";
                essayCover.style.backgroundPosition = "center";

                // const photoViewingWindowBody=document.getElementById("photoViewingWindowBody")
                // fetch("/writingActivity1/photoViewingWindowHandler",{method:"GET"})
                // .then(response=>{return response.text();})
                // .then(html=>{photoViewingWindowBody.innerHTML=html;});
                displayPhoto(albumID); 
                selectedAlbumID=albumID;
            }

        })
    });
}

function displayPhoto(albumID){
    let photoViewingWindowBody=document.getElementById("photoViewingWindowBody");
    photoViewingWindowBody.innerHTML="";
    $.ajax({
        url:"/myalbum/loadRawAlbum",
        type:"POST",
        data:{"albumID":albumID},
        success:function(response){
            renderPhotos("photoViewingWindowBody",'photoViewingWindowLabel',response);
        }
    })
}

function renderPhotos(photoContainer,albumNameContainer,album){
    var photoViewingWindowBody=document.getElementById(photoContainer);
    var photos=album.photos;
    for(let photoID in photos){
        var photoDirectory = photos[photoID]["photoDirectory"];
        var photoDescription_byStudent = photos[photoID]["photoDescription_byStudent"];
        var photoDescription_byModel = photos[photoID]["photoDescription_byModel"];
        let photoCard=createPhotoCard(photoID,photoDirectory,photoDescription_byStudent,photoDescription_byModel);
        photoViewingWindowBody.appendChild(photoCard);
    }
    let photoViewingWindowLabel=document.getElementById(albumNameContainer)
    photoViewingWindowLabel.innerText=album["albumName"];
}

function createPhotoCard(photoID,photoDirectory,photoDescription_byStudent,photoDescription_byModel){
    let photoCard=document.createElement("div");photoCard.className="card clickable-card mb-2";
    let photo=document.createElement("img"); photo.className="card-img-top object-fit-cover album-cover";
    photo.src="/cmphotos/"+photoDirectory;
    let photoDescriptionContainer=document.createElement("div"); photoDescriptionContainer.className="card-body";
    let photoDescription=document.createElement("p");
    if(photoDescription_byStudent){
        photoDescription.innerText=photoDescription_byStudent;
    }
    else{
        photoDescription.innerText=photoDescription_byModel;
    }
    photoDescriptionContainer.appendChild(photoDescription);
    photoCard.appendChild(photo); photoCard.appendChild(photoDescriptionContainer);
    return photoCard
}

function loadOptions(){
    choiceContainer=document.getElementById("albumSelectWindowBody");
    var selectButton=document.getElementById("selectAlbum");
    return $.ajax({
        url:"/myalbums/browseGood",
        type:"get",
        success:function(response){
            response.forEach(option=>{
                let albumID=option["albumID"];
                let albumName=option["albumName"];
                let dateCreated=option["dateCreated"];
                let photoDirectory=option["photoDirectory"];
                let checkedStat=false;
                if(albumID==selectedAlbumID){
                    checkedStat=true;
                }

                thumbnail=createThumbnail(albumID,albumName,dateCreated,photoDirectory,checkedStat);

                thumbnail.addEventListener("change",function(){
                    if(albumID){

                    }
                });

                choiceContainer.appendChild(thumbnail);
                setTimeout(function() {
                    thumbnail.style.opacity=1;
                }, 0);
            });
        
            var radios = document.querySelectorAll('input[type=radio][name=album]');
            var submitButton = document.getElementById("selectAlbum");
            submitButton.disabled = true;  // Disable the button initially
        
            radios.forEach(function(radio) {
                radio.addEventListener('change', function() {
                    if (this.checked && this.value!=selectedAlbumID) {
                        submitButton.disabled = false;
                    }
                    else{
                        submitButton.disabled=true;
                    }
                });
            }); 
        },
        error:function(){

        }
    });
}

function createThumbnail(albumID,albumName,dateCreated,photoDirectory,checkedStat=false){
    let label=document.createElement("label");
    label.className="col-12 col-xl-3 col-lg-4 col-md-6 p-2";
    label.style="height:300px;";
    let input=document.createElement("input");
    input.type="radio";
    input.className="radioImage";
    input.name="album",
    input.value=albumID;
    input.checked=checkedStat;

    if(albumID==""){
        input.checked=true;
    }


    let buttonReplacement=document.createElement("div");
    buttonReplacement.className="card border-2 rounded-3 radioReplacement h-100";
    let image=document.createElement("img");
    image.className="card-img cover-img";
    image.src=photoDirectory;
    let imageOverlay=document.createElement("div");
    imageOverlay.className="card-img-overlay overlay-selected d-flex align-items-end";
    let albumTextContainer=document.createElement("div");
    let title=document.createElement("h5");
    title.className="text-white";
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
    
    label.appendChild(input);
    label.appendChild(buttonReplacement);

    return label;
}

function addLineSpace(){
    var essayWritingBody=document.getElementById("essayContent");
    essayWritingBody.addEventListener("keydown",function(e){
        if (e.key === 'Enter') {
            document.execCommand('insertHTML', false, '\n\n');
        }
    });
}
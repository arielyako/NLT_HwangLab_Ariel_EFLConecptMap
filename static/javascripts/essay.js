function saveEssay() {
    var saveButton = document.getElementById("saveButton");
    var lastSaveTime = 0;

    // Add a click event listener to the button
    saveButton.addEventListener("click", function(event) {
        saveEssayHandler();
    });

    document.addEventListener('keydown', e => {
        var currentTime = new Date().getTime();

        if (e.ctrlKey && e.key === 's') {
            // If less than 5 seconds have passed since the last Ctrl+S press, prevent the action
            if (currentTime - lastSaveTime < 5000) {
                e.preventDefault();
                return;
            }

            // Prevent the Save dialog to open
            e.preventDefault();

            // Call the save handler
            saveEssayHandler();

            // Update the last save time
            lastSaveTime = currentTime;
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

function saveEssayHandler(){
    // let popup=displayProcessing();
    notify('<div class="spinner-border spinner-border-sm" role="status"> <span class="visually-hidden">Loading...</span> </div> saving...')
    var saveButton = document.getElementById("saveButton");
    saveButton.disabled=true;

    var essayContent = document.getElementById("essayContent");
    var essayTitle = document.getElementById("essayTitle");

    // Get the text inside the div
    var essayContent = essayContent.innerHTML;
    essayContent=essayContent.replace(/<div>/g, "\n")
    essayContent=essayContent.replace(/<\/div>/g, "")
    var essayTitle = essayTitle.textContent || essayTitle.innerText;

    // Log the text to the console
    console.log(essayContent);
    // <div class="toast align-items-center" role="alert" aria-live="assertive" aria-atomic="true" id="successToast">
    //         <div class="d-flex">
    //           <div class="toast-body">
    //             Hello, world! This is a toast message.
    //           </div>
    //           <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
    //         </div>
    //       </div>
    $.ajax({ 
        url: '/writingActivity1/save', 
        type: 'POST', 
        data: { 'essayContent': essayContent, 'essayTitle':essayTitle }, 
        success: function() { 
            // let notification = document.createElement('div');
            // notification.className="toast p-3 bg-success";
            // notification.setAttribute('role', 'alert');
            // notification.setAttribute('aria-live', 'assertive');
            // notification.setAttribute('aria-atomic', 'true');
            // let dflex=document.createElement('div');
            // dflex.className="d-flex"
            // let toastBody=document.createElement('div');
            // toastBody.textContent="saved";
            // let closeButton=document.createElement('button');
            // closeButton.className="btn-close me-2 m-auto"; closeButton.setAttribute("data-bs-dismiss","toast"); closeButton.setAttribute("aria-label","Close");
            // dflex.appendChild(toastBody); dflex.appendChild(closeButton);
            // notification.appendChild(dflex);

            // toastContainer=document.getElementById("toastContainer")
            // toastContainer.appendChild(notification)
            // let notificationToast=bootstrap.Toast.getOrCreateInstance(notification)
            // notificationToast.show();
            document.getElementById("toastContainer").innerHTML="";
            notify("saved",background="bg-success");
            setTimeout(function () {
                saveButton.disabled = false;
            }, 5000);
        }, 
        error: function(error) { 
            var toastElList = [].slice.call(document.querySelectorAll('.toast'))
            var toastList = toastElList.map(function (toastEl) {
                return new bootstrap.Toast(toastEl)
            })
            toastList.forEach(toast => toast.show()); // This shows the toast
            $('.toast-body').html("Failed to save"); // This sets the message of the toast
        } 
    });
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


function displayProcessing(){
    let popup = document.createElement('div');
    popup.className='rounded-pill bg-body-tertiary z-1'

    // Create a spinner element
    let spinner = document.createElement('div');
    spinner.className = 'spinner';
    popup.appendChild(spinner);

    document.body.appendChild(popup);
    return popup;
}

function displaySuccess(popup,message){
    popup.textContent = message;
    popup.className='save-popup'
    // Remove the popup after 1 second
    setTimeout(function() {
        popup.style.opacity = 0;
    
        // Remove the popup after the transition is complete
        setTimeout(function() {
            document.body.removeChild(popup);
        }, 900);  // Adjust this value to match the duration of your transition
    }, 1000);
}

function displayFailed(popup,message){
    popup.textContent = message;
    popup.className='save-popup'
    // Remove the popup after 1 second
    setTimeout(function() {
        popup.style.opacity = 0;
    
        // Remove the popup after the transition is complete
        setTimeout(function() {
            document.body.removeChild(popup);
        }, 900);  // Adjust this value to match the duration of your transition
    }, 1000);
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

function albumBrowse_essayWriting1(){
    let albumIDs = Array.from(document.querySelectorAll('[albumID]')).map(el => el.getAttribute('albumID'));
    
    albumIDs.forEach(albumID =>{
        document.getElementById("album-"+albumID).addEventListener("click", function(event) {
            albumIDs.forEach(albumID_2 =>{
                document.getElementById("albumOverlay-"+albumID_2).classList.add("deselect-album-bg1");
                document.getElementById("albumOverlay-"+albumID_2).classList.remove("album-select-effect1");
            });
            document.getElementById("albumOverlay-"+albumID).classList.remove("deselect-album-bg1");
            document.getElementById("albumOverlay-"+albumID).classList.add("album-select-effect1");
            document.getElementById("selectAlbum").disabled=false;
            let selectedAlbumID=albumID
            selectAlbum(selectedAlbumID);
        });
        
    });
}

function countWords() {
    var text = document.getElementById('essayContent').innerText;
    var words = text.trim().split(" ");
    var nonEmptyWords = words.filter(function(str) { return str != "" });
    var count = nonEmptyWords.length;
    document.getElementById('wordCount').innerHTML = count;
  }

function selectAlbum(albumID){
    var selectButton=document.getElementById("selectAlbum");
    var preFinalizeButton=document.getElementById("preFinalizeButton");
    var essayCover=document.getElementById("essayCover")
    var albumSelectWindow=$("#albumSelectWindow");
    var photoViewingWindowButton=document.getElementById("photoViewingWindowButton")
    selectButton.addEventListener("click",function(event){
        selectButton.disabled=true;
        $.ajax({
            url:'/writingActivity1/selectAlbum',
            type: 'POST',
            data: {'selectedAlbumID':albumID},
            success: function(FlaskResponse){
                albumSelectWindow.modal('hide');
                selectButton.disabled=false;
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
            for(var photoID in response.photos){
                var photoDirectory = response.photos[photoID]["photoDirectory"];
                var photoDescription_byStudent = response.photos[photoID]["photoDescription_byStudent"];
                var photoDescription_byModel = response.photos[photoID]["photoDescription_byModel"];
                let photoCard=createPhotoCard(photoID,photoDirectory,photoDescription_byStudent,photoDescription_byModel);
                photoViewingWindowBody.appendChild(photoCard);
            }
            let photoViewingWindowLabel=document.getElementById("photoViewingWindowLabel")
            photoViewingWindowLabel.innerText=response["albumName"];
        }
    })
}

function createPhotoCard(photoID,photoDirectory,photoDescription_byStudent,photoDescription_byModel){
    let photoCard=document.createElement("div");photoCard.className="card clickable-card mb-2";
    let photo=document.createElement("img"); photo.className="card-img-top object-fit-cover album-cover";
    photo.src="/cmphotos/"+photoDirectory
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
    $.ajax({
        url:"/myalbums/browseGood",
        type:"get",
        success:function(response){
            response.forEach(option=>{
                let albumID=option["albumID"];
                let albumName=option["albumName"];
                let dateCreated=option["dateCreated"];
                let photoDirectory=option["photoDirectory"];

                thumbnail=createThumbnail(albumID,albumName,dateCreated,photoDirectory);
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
                    if (this.checked) {
                        submitButton.disabled = false;
                    }
                });
            }); 
        },
        error:function(){

        }
    });
}

function createThumbnail(albumID,albumName,dateCreated,photoDirectory){
    let label=document.createElement("label");
    label.className="col-12 col-xl-3 col-lg-4 col-md-6 p-2";
    label.style="height:300px;";
    let input=document.createElement("input");
    input.type="radio";
    input.className="radioImage";
    input.name="album",
    input.value=albumID;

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
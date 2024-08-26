var workedPhotos={};
var additionalUploaders=[];
var workedPhotosCoverRadio={};
var locked=false;

function smoothSwap(toBeShown,toBeHidden,duration="200"){
    toBeShown.style.display="flex";
    setTimeout(() => {
        toBeShown.style.opacity=1;
        toBeShown.style.top="0px";
    }, duration);
    toBeHidden.style.top="-20px";
    toBeHidden.style.opacity=0;
    setTimeout(() => {
        toBeHidden.style.display="none";
    },duration);
}

function saveDescription(photoID,p,buttons,previousText){
    var saveButton = buttons.saveButton;
    let saveButtonContent=saveButton.innerHTML;
    var cancelButton = buttons.cancelButton;
    var deleteButton = buttons.deleteButton;
    var editDescriptionButton=buttons.editDescriptionButton;

    p.contentEditable=false;
    p.style.opacity=0.5;
    saveButton.disabled=true;
    cancelButton.disabled=true;
    deleteButton.disabled=true;
    saveButton.innerHTML='<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>';

    var newDescription=p.innerText.trim();

    function restoreElements(saveButton,cancelButton,deleteButton,p){
        p.contentEditable="plaintext-only";
        p.style.opacity=1;
        saveButton.disabled=true;
        cancelButton.disabled=false;
        deleteButton.disabled=false;
        saveButton.innerHTML=saveButtonContent;
    }

    if(newDescription!== ""&newDescription!==previousText){
        return new Promise((resolve,reject)=>{
            $.ajax({
                url:'/albumCompose/saveEditDescription',
                type:'POST',
                data:{'targetedPhotoID':photoID,'photoDescription_byStudent':newDescription},
                success: function(){
                    restoreElements(saveButton,cancelButton,deleteButton,p);
                    notify("edit saved","bg-success");

                    p.contentEditable=true;
                    p.opacity=1;
                    // p.blur();
                    removeUnsavedState(p,editDescriptionButton);
                    resolve(newDescription);
                },
                error: function(jqXHR) { 
                    // console.log(error['errorMessage']);
                    restoreElements(saveButton,cancelButton,deleteButton,p);
                    addUnsavedState(p,editDescriptionButton);
                    saveButton.disabled=false;
                    reject({"msg":jqXHR.responseText,"bg":"bg-danger text-white"});
                } 
            });
            
            
        });
    }
    else if(newDescription==previousText){
        // notify("press cancel if you want to keep the description",background="bg-warning text-dark");
        restoreElements(saveButton,cancelButton,deleteButton,p);
        return Promise.reject({"msg":"press cancel if you want to keep the description","bg":"bg-warning text-dark"});
    }
    else{
        restoreElements(saveButton,cancelButton,deleteButton,p);
        removeUnsavedState(p,editDescriptionButton);
        p.innerText=previousText;
        //notify("description can't be blank",background="bg-warning text-dark");
        return Promise.reject({"msg":"description can't be blank","bg":"bg-warning text-dark"});
    }
}

function cancel(previousText){

}

function addUnsavedState(p,editDescriptionButton){
    p.classList.add("border-start","border-warning-subtle","ps-3");
    p.style.backgroundImage="linear-gradient(90deg, rgba(223,164,24,0.38) 0%, rgba(0,0,0,0) 62%)";
    editDescriptionButton.innerHTML=`<i class="bi bi-exclamation-triangle-fill"></i> unsaved description`;
    editDescriptionButton.classList.remove("btn-primary");
    editDescriptionButton.classList.add("btn-warning");
}

function removeUnsavedState(p,editDescriptionButton){
    p.classList.remove("border-start","border-warning-subtle","ps-3");
    p.style.backgroundImage=null;
    editDescriptionButton.innerHTML=`<i class="bi bi-floppy-fill"></i> edit description`;
    editDescriptionButton.classList.add("btn-primary");
    editDescriptionButton.classList.remove("btn-warning");
}

function deletePhoto(photoID,buttons,input,thisDiv){
    var saveButton = buttons.saveButton;
    var cancelButton = buttons.cancelButton;
    var deleteButton = buttons.deleteButton;
    var editDescriptionButton=buttons.editDescriptionButton;

    var currentChild=thisDiv.parentElement.childNodes.length;

    saveButton.disabled=true;
    cancelButton.disabled=true;
    deleteButton.disabled=true;
    editDescriptionButton.disabled=true;
    deleteButton.innerHTML=`<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>`;

    $.ajax({
        url:'/albumCompose/deletePhoto',
        type:'DELETE',
        data:{'targetedPhotoID':photoID},
        success: function(){


            var currentPhotosCount=Object.keys(workedPhotos).length;
            console.log(currentPhotosCount);
            if(currentPhotosCount<3){
                var additionalUploader=createUploader();
                additionalUploaders.push(additionalUploader);
                thisDiv.parentElement.appendChild(additionalUploader);

            }


            if(input.checked){
                //TODO: use workedPhoto object to scan which one is good for the next 
                for(pID in workedPhotos){
                    if(pID!==photoID){
                        workedPhotosCoverRadio[pID].checked=true;
                        setCover(pID,workedPhotosCoverRadio[pID]);
                        break;
                    }
                    else{
                        continue;
                    }
                }
            }

            //for nicer look
            saveButton.disabled=false;
            cancelButton.disabled=false;
            deleteButton.disabled=false;
            editDescriptionButton.disabled=false;
            deleteButton.innerHTML=`<i class="bi bi-trash-fill icon-name-swap-ic"></i> <span class="icon-name-swap-nm d-md-none">delete</span>`;

            //actually removing the elements
            thisDiv.style.opacity=0;
            thisDiv.style.position="relative";
            thisDiv.style.top="50px";
            delete(workedPhotos[[photoID]]);
            setTimeout(() => {
                thisDiv.remove();
            },"300");
        },
        error: function(jqXHR){
            saveButton.disabled=false;
            cancelButton.disabled=false;
            deleteButton.disabled=false;
            editDescriptionButton.disabled=false;
            deleteButton.innerHTML=`<i class="bi bi-trash-fill icon-name-swap-ic"></i> <span class="icon-name-swap-nm d-md-none">delete</span>`;

            notify("something happened :"+jqXHR.responseText);
        }
    });

    
}

function setCover(photoID,coverToggle){
    // var radios = document.getElementsByName("cover");

    // for (let i=0, iLen=radios.length; i<iLen; i++) {
    //     radios[i].disabled = true;
    // }

    for(let pID in workedPhotosCoverRadio){
        workedPhotosCoverRadio[pID].disabled=true;
    }
    coverToggle.innerHTML=`<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>`;

    $.ajax({
        url:'/albumCompose/setCover',
        type:'POST',
        data:{'targetedPhotoID':photoID},
        success: function(){
            // for (let i=0, iLen=radios.length; i<iLen; i++) {
            //     radios[i].disabled = false;
            // }
            coverToggle.innerHTML=`<i class="bi bi-check check-icon"></i> cover`
        },
        error: function(jqXHR) { 
            notify("something happened :"+jqXHR.responseText);
        },
        complete:function(){
            for(let pID in workedPhotosCoverRadio){
                workedPhotosCoverRadio[pID].disabled=false;
            }
        } 
    });
}

function createPhoto_forAlbumCompose(photoID,photoDirectory,photoDescription_byModel,photoDescription_byStudent,cover) {
    var previousText="";
    // Create each element
    var newDiv = document.createElement("div");
    var cardDiv = document.createElement("div");
    var img = document.createElement("img");
    var cardBodyDiv = document.createElement("div");
    var p = document.createElement("p");
    var buttonsDiv = document.createElement("div");
    var rowDiv1 = document.createElement("div");
    var colDiv1 = document.createElement("div");
    var editDescriptionButton = document.createElement("button");
    var rowDiv2 = document.createElement("div");
    var colDiv2 = document.createElement("div");
    var saveButton = document.createElement("button");
    var colDiv3 = document.createElement("div");
    var cancelButton = document.createElement("button");
    var rowDiv3 = document.createElement("div");
    var colDiv4 = document.createElement("div");
    var coverToggle = document.createElement("label");
    var input = document.createElement("input")
    var colDiv5 = document.createElement("div");
    var deleteButton = document.createElement("button");
    

    // Set attributes and content for each element
    newDiv.className = "col-xl-3 col-lg-4 col-md-6 col-12 p-2";
    newDiv.style.transition="all 0.2s ease-out";
    cardDiv.className = "card rounded-4 hover-card";

    img.className = "card-img-top object-fit-cover album-cover rounded-bottom-0 rounded-4";
    img.src = "cmphotos/"+photoDirectory;
    img.alt = "Card image cap";

    cardBodyDiv.className = "card-body";

    p.className = "card-text p-1";
    if(!locked){
        p.contentEditable = "plaintext-only";
    }
    p.style.height = "100px";
    p.style.overflowY = "auto";

    if(photoDescription_byStudent !== null && photoDescription_byStudent.trim() !== ""){
        p.textContent = photoDescription_byStudent;
        previousText=photoDescription_byStudent;
    }
    else{
        p.textContent = photoDescription_byModel;
        previousText= photoDescription_byModel;
    }

    buttonsDiv.className = "p-2";

    rowDiv1.className = "row p-0 mt-1 position-relative";
    colDiv1.className = "col-12 p-1";
    editDescriptionButton.className = "btn btn-primary rounded-pill w-100";
    editDescriptionButton.textContent = "edit description";
    rowDiv1.style.transition="all 0.2s ease-out"
    rowDiv1.style.opacity=1;
    rowDiv1.style.top="0px"

    rowDiv2.className = "row p-0 mt-1 position-relative";
    rowDiv2.style.display="none";
    rowDiv2.style.opacity=0;
    rowDiv2.style.top="-20px";
    rowDiv2.style.transition="all 0.2s ease-out"
    colDiv2.className = "col-md-6 col-12 p-1";
    saveButton.className = "btn btn-primary rounded-pill w-100";
    saveButton.innerHTML='<i class="bi bi-floppy2"></i> save</button>';
    saveButton.disabled=true;
    colDiv3.className = "col-md-6 col-12 p-1";
    cancelButton.className = "btn btn-secondary rounded-pill w-100";
    cancelButton.textContent = "cancel";


    rowDiv3.className = "row p-0 mt-1";
    input.className="btn-check"
    input.type="radio";
    input.name="cover";
    input.id="coverToggle-"+photoID;
    input.value=photoID;
    if(cover=="True"||cover==true||cover=="true"){
        input.checked=true;
    }
    else{
        input.checked=false;
    }
    colDiv4.className = "col-md-6 col-12 p-1";
    coverToggle.className = "btn btn-outline-primary rounded-pill w-100";
    coverToggle.setAttribute("for","coverToggle-"+photoID)
    coverToggle.innerHTML = `<i class="bi bi-check check-icon"></i> cover`;
    colDiv5.className = "col-md-6 col-12 p-1";
    deleteButton.className = "btn btn-light bg-body-tertiary rounded-pill w-100 text-danger";
    deleteButton.innerHTML = `<i class="bi bi-trash-fill icon-name-swap-ic"></i> <span class="icon-name-swap-nm d-md-none">delete</span>`;
    deleteButton.disabled=locked;

    // Append elements
    colDiv1.appendChild(editDescriptionButton);
    rowDiv1.appendChild(colDiv1);
    colDiv2.appendChild(saveButton);
    rowDiv2.appendChild(colDiv2);
    colDiv3.appendChild(cancelButton);
    rowDiv2.appendChild(colDiv3);
    colDiv4.appendChild(input);
    colDiv4.appendChild(coverToggle);
    colDiv5.appendChild(deleteButton);
    rowDiv3.appendChild(colDiv4);
    rowDiv3.appendChild(colDiv5);
    buttonsDiv.appendChild(rowDiv1);
    buttonsDiv.appendChild(rowDiv2);
    buttonsDiv.appendChild(rowDiv3);
    cardBodyDiv.appendChild(p);
    cardBodyDiv.appendChild(buttonsDiv);
    cardDiv.appendChild(img);
    cardDiv.appendChild(cardBodyDiv);
    newDiv.appendChild(cardDiv);

    workedPhotosCoverRadio[photoID]=input;

    var buttons={
        editDescriptionButton:editDescriptionButton,
        saveButton: saveButton,
        cancelButton: cancelButton,
        deleteButton: deleteButton
    }

    editDescriptionButton.disabled=locked;

    if(!locked){
        editDescriptionButton.addEventListener("click",function(){
            p.focus();
            // Create a range object
            let range = document.createRange();
            // Set the range to the end of the paragraph
            range.selectNodeContents(p);
            range.collapse(false); // Collapse the range to the end point. false means collapse to end rather than the start
            // Get the selection object
            let selection = window.getSelection();
            // Remove any existing ranges
            selection.removeAllRanges();
            // Add the new range
            selection.addRange(range);
        });
    }
    
    saveButton.addEventListener("click",function(){
        saveDescription(photoID,p,buttons,previousText).then(function(result) {
            previousText = result;
        }).catch(function(error){
            notify("couldn't save description. Please show this error to your teacher: "+error["msg"],error["bg"]);
        }).finally(function(){
            smoothSwap(rowDiv1,rowDiv2);
        });
    });

    input.addEventListener("change",function(){
        setCover(photoID,coverToggle);    
    })

    if(!locked){
        p.addEventListener("focus",function(){
            smoothSwap(rowDiv2,rowDiv1);
            // previousText=p.innerText;
            removeUnsavedState(p,editDescriptionButton);
        });
    }

    p.addEventListener("input",function(){
        if(p.innerText.trim()!==previousText&p.innerText.trim() !== ""){
            saveButton.disabled=false;
        }
        else{
            saveButton.disabled=true;
        }
    });

    p.addEventListener("keydown",function(event){
        if(event.keyIdentifier=='U+000A' || event.keyIdentifier=='Enter' || event.keyCode==13){
            event.preventDefault();
            // previousText=p.innerText;
            //do save function
            saveDescription(photoID,p,buttons,previousText,smoothSwap(rowDiv1,rowDiv2)).then(function(result) {
                previousText = result;
            }).catch(function(error){
                notify("couldn't save description. Please show this error to your teacher: "+error["msg"],error["bg"]);
            });
        }
    });

    p.addEventListener("focusout",function(event){
        if(event.relatedTarget!==saveButton&&event.relatedTarget!==cancelButton&&event.relatedTarget!==input&&event.relatedTarget!==deleteButton){
            smoothSwap(rowDiv1,rowDiv2);
            console.log(event.relatedTarget);
            // p.textContent=previousText;
            if(p.textContent.trim()!=previousText){
                //add unsaved state
                addUnsavedState(p,editDescriptionButton);
            }
        }
    });

    cancelButton.addEventListener("click",function(){
        smoothSwap(rowDiv1,rowDiv2);
        p.textContent=previousText;
        saveButton.disabled=true;

        editDescriptionButton.innerHTML=`<i class="bi bi-floppy-fill"></i> edit description`;
        editDescriptionButton.classList.add("btn-primary");
        editDescriptionButton.classList.remove("btn-warning");
    });

    if(!locked){
        deleteButton.addEventListener("click",function(){
            deletePhoto(photoID,buttons,input,newDiv);
        });
    }

    // Append the new div to the body (or any other container)
    return newDiv;
}

function createUploader(divID=null){
    let newDiv=document.createElement("div");
    let card=document.createElement("div");
    let cardBody=document.createElement("div");
    newDiv.className="col-xl-3 col-lg-4 col-md-6 col-12 p-2 d-none d-md-block";
    card.className="card add-essay clickable-card h-100 rounded-4";
    cardBody.className="card-body add-essay d-flex flex-column align-items-center justify-content-center";

    let p1=document.createElement("p");
    p1.className="highlight-content";
    p1.innerHTML=`<i class="bi bi-image-fill"></i>+`;

    let p2=document.createElement("p");
    p2.className="highlight-content fs-6 text-center";
    p2.innerText=`drag photo here to upload or click to browse`;

    cardBody.appendChild(p1);
    cardBody.appendChild(p2);
    // cardBody.innerHTML=`<span class="highlight-content"><i class="bi bi-image-fill"></i>+</span>`;

    card.setAttribute("data-bs-toggle","modal");
    card.setAttribute("data-bs-target","#photoUploadWindow");

    if(divID!==null){
        newDiv.id=divID;
    }

    newDiv.style.minHeight="580px";

    card.appendChild(cardBody);
    newDiv.appendChild(card);

    var isUploading=false;
    
    // when file is inside drag area
    cardBody.addEventListener("dragover", (event) => {
        event.preventDefault();
        if(!isUploading){
            p2.innerText=`release to upload`;
        }
    });
    // when file leave the drag area
    cardBody.addEventListener("dragleave", () => {
        // console.log('File left the drag area');
        if(!isUploading){p2.innerText=`drag photo here to upload or click to browse`;}
        
    });
    // when file is dropped
    cardBody.addEventListener("drop", (event) => {
        event.preventDefault();
        // console.log('File is dropped in drag area');
        if(!isUploading){
            isUploading=true;
            let photoFile = event.dataTransfer.files[0]; // grab single file even of user selects multiple files
            
            if (!photoFile.type.startsWith('image/')) {
                notify("File is not an image","bg-danger");
                p2.innerText=`drag photo here to upload or click to browse`;
                isUploading=false;
                return;
            }

            p2.innerText=`waiting for upload`;
            let uploadingNotification=notify(message=`uploading...`,background="bg-body-tertiary",autoHide=false);

            // var formData = new FormData();
            // formData.append('photoFile',photoFile);

            // $.ajax({
            //     url:'/albumCompose/uploadPhoto',
            //     type:'POST',
            //     data:formData,
            //     processData: false,
            //     contentType: false, 
            //     success:function(){
            //         notify("upload success","bg-success");
            //     },
            //     error:function(jqXHR){
            //         notify("upload failed "+jqXHR.responseText,"bg-danger");
            //     },
            //     complete:function(){
            //         uploadingNotification.hide();
            //         isUploading=false;
            //         p2.innerText=`drag photo here to upload or click to browse`;
            //     }
            // });

            uploadPhotoHandler("photoListContainer",photoFile).done(function(){
                notify("upload success","bg-success");
            }).always(function(){
                uploadingNotification.hide();
                isUploading=false;
                p2.innerText=`drag photo here to upload or click to browse`;
            });
        }
    });

    return newDiv;
}

function createMobileUploader(){
    var mobileUploadButton=document.createElement("button");
    mobileUploadButton.classList="position-fixed bottom-0 start-50 btn btn-primary d-md-none shadow translate-middle mb-3";
    mobileUploadButton.innerHTML=`upload`
    mobileUploadButton.setAttribute("data-bs-toggle","modal");
    mobileUploadButton.setAttribute("data-bs-target","#photoUploadWindow");
    document.body.appendChild(mobileUploadButton);
}

function displayPhoto(container,albumNameContainer){
    var photoViewingWindowBody=document.getElementById(container);
    var albumNameContainer=document.getElementById(albumNameContainer)
    return new Promise((resolve,reject)=>{
        $.ajax({
            url:"/myalbum/loadRawAlbum",
            type:"POST",
            success:function(response){
                photoViewingWindowBody.style.opacity=0;
                albumNameContainer.innerHTML="";
                albumNameContainer.contentEditable="plaintext-only";
                albumNameContainer.innerText=response["albumName"];

                locked=response.locked;
    
                setTimeout(() => {
                    photoViewingWindowBody.innerHTML="";
                    
                    for(var photoID in response.photos){
                        //attributes
                        var photoDirectory = response.photos[photoID]["photoDirectory"];
                        var photoDescription_byStudent = response.photos[photoID]["photoDescription_byStudent"];
                        var photoDescription_byModel = response.photos[photoID]["photoDescription_byModel"];
                        var cover=response.photos[photoID]["cover"];
                        //create the photo card
                        let photoCard=createPhoto_forAlbumCompose(photoID,photoDirectory,photoDescription_byModel,photoDescription_byStudent,cover);

                        workedPhotos[photoID]=photoCard;
                        photoViewingWindowBody.appendChild(photoCard);
                    }
                    if(!locked){
                        var mandatoryUploader=createUploader("mandatoryUploader");
                        createMobileUploader();
                        photoViewingWindowBody.appendChild(mandatoryUploader);
                    }
    
                    photoViewingWindowBody.style.opacity=1;
    
                    var numberOfCurrentPhotos=Object.keys(response.photos).length;
                    console.log(response.minPhotos);
                    console.log(numberOfCurrentPhotos<response.minPhotos);
                    if(numberOfCurrentPhotos<response.minPhotos){
    
                        let photoLeft=response.minPhotos-numberOfCurrentPhotos;
                        for(let i=0;i<=photoLeft-2;i++){
                            let additionalUploader=createUploader();

                            additionalUploaders.push(additionalUploader);
                            photoViewingWindowBody.appendChild(additionalUploader);
                            
                        }
                    }

                    console.log(workedPhotos);

                    resolve();
                },200);
                
                
            },
            error:function(jqXHR){
                albumNameContainer.innerHTML="";
                photoViewingWindowBody.innerHTML="";

                notify("fail to load album. Please contact the teacher and show this message: "+jqXHR.responseText,"bg-danger text-white");
                reject();
            }
        })
    }) 
}

function uploadPhoto(container){
    photoUploadButton.addEventListener("click", function() {
        //some function
        var photoUploadButton = document.getElementById("photoUploadButton");
        var photoUploadWindow=$("#photoUploadWindow");
        var fileInput = document.getElementById('photoFileUpload');
        var cancelUploadButton=document.getElementById("cancelUploadButton")
        var closeButtonUploadWindow=document.getElementById("closeButtonUploadWindow");

        photoUploadButton.disabled=true;
        cancelUploadButton.disabled=true;
        closeButtonUploadWindow.disabled=true;
        fileInput.disabled=true;
        photoUploadButton.innerHTML='<div class="spinner-border spinner-border-sm" role="status"><span class="visually-hidden">Loading...</span></div>'
        
        var photoFile = fileInput.files[0];

        // var formData = new FormData();
        // formData.append('photoFile',photoFile);

        // var mandatoryUploader=document.getElementById("mandatoryUploader");
        // var photoListContainer=document.getElementById(container);

        // $.ajax({
        //     url:'/albumCompose/uploadPhoto',
        //     type:'POST',
        //     data:formData,
        //     processData: false,
        //     contentType: false,
        //     success:function(response){
        //         if (photoUploadWindow){
        //             photoUploadWindow.modal('hide');
        //         }

        //         fileInput.value=null;
        //         document.getElementById("imagePreview").removeAttribute("src");

        //         let photoID=response["photoID"];
        //         let photoDirectory = response["photoDirectory"];
        //         let photoDescription_byStudent = response["photoDescription_byStudent"];
        //         let photoDescription_byModel = response["photoDescription_byModel"];
        //         let cover=response["cover"];

        //         let photoCard=createPhoto_forAlbumCompose(photoID,photoDirectory,photoDescription_byStudent,photoDescription_byModel,cover);
        //         workedPhotos[photoID]=photoCard;
        //         photoListContainer.insertBefore(photoCard,mandatoryUploader);

        //         if(additionalUploaders.length>0){
        //             let removedAdditionalUploader=additionalUploaders.pop();
        //             removedAdditionalUploader.remove();
        //         }

        //         // photoUploadButton.disabled=false;
                
        //     },
        //     error: function(jqXHR) { 
        //         notify("upload failed "+jqXHR.responseText,"bg-danger");
        //         photoUploadButton.disabled=false;
        //     },
        //     complete:function(){
        //         cancelUploadButton.disabled=false;
        //         closeButtonUploadWindow.disabled=false;
        //         fileInput.disabled=false;
        //         photoUploadButton.innerHTML='upload';
        //     }

        // });

        uploadPhotoHandler(container,photoFile).done(function(){
            fileInput.value=null;
            document.getElementById("imagePreview").removeAttribute("src");
            photoUploadWindow.modal('hide');
        }).fail(function(){
            photoUploadButton.disabled=false;
        }).always(function(){
            cancelUploadButton.disabled=false;
            closeButtonUploadWindow.disabled=false;
            fileInput.disabled=false;
            photoUploadButton.innerHTML='upload';
        });
    });
}

function uploadPhotoHandler(container,photoFile){
    var formData = new FormData();
    formData.append('photoFile',photoFile);

    var mandatoryUploader=document.getElementById("mandatoryUploader");
    var photoListContainer=document.getElementById(container);

    return $.ajax({
        url:'/albumCompose/uploadPhoto',
        type:'POST',
        data:formData,
        processData: false,
        contentType: false,
        success:function(response){

            let photoID=response["photoID"];
            let photoDirectory = response["photoDirectory"];
            let photoDescription_byStudent = response["photoDescription_byStudent"];
            let photoDescription_byModel = response["photoDescription_byModel"];
            let cover=response["cover"];

            let photoCard=createPhoto_forAlbumCompose(photoID,photoDirectory,photoDescription_byStudent,photoDescription_byModel,cover);
            workedPhotos[photoID]=photoCard;
            photoListContainer.insertBefore(photoCard,mandatoryUploader);

            if(additionalUploaders.length>0){
                let removedAdditionalUploader=additionalUploaders.pop();
                removedAdditionalUploader.remove();
            }      
        },
        error: function(error) { 
            alert("failed to upload, please contact the teacher. ", error)
        }
    });
}

function updateAlbumName(){
    //setup before functions
    var albumNameContainer=document.getElementById("albumName");
    var currentAlbumName=albumNameContainer.innerText;

    albumNameContainer.addEventListener("focus",function(){
        currentAlbumName=albumNameContainer.innerText;
    })

    albumNameContainer.addEventListener("focusout",function(){
        if(albumNameContainer.innerText!==currentAlbumName){
            doneTyping();
        }
    });

    albumNameContainer.addEventListener("keydown",function(e){
        if (e.key == "Enter") {  // If the key pressed was the Enter key
            e.preventDefault();  // Prevent the default action
            if(albumNameContainer.innerText!==currentAlbumName){
                doneTyping();
            }
        }
    });

    //user is "finished typing," do something
    function doneTyping () {
        var albumName=document.getElementById("albumName").innerHTML;
        $.ajax({
            url:'/albumCompose/updateAlbumName',
            type:'POST',
            data:{'albumName':albumName},
            success:function(){
                console.log("success");
                notify("album name changed","bg-success");
            },
            error: function(error) { 
                console.log(error['errorMessage']); 
            }
        });
    }
}
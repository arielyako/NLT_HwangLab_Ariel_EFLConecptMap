function saveEssay(){
    var saveButton = document.getElementById("saveButton");
    // Add a click event listener to the button
    saveButton.addEventListener("click", function(event) {
        saveEssayHandler();
        event.target.disabled = true;
        // Enable the button after 1 second
        setTimeout(function () {
            event.target.disabled = false;
        }, 5000);
    });
    document.addEventListener('keydown', e => {
        if (e.ctrlKey && e.key === 's') {
            // Prevent the Save dialog to open
            e.preventDefault();
            saveEssayHandler();
            // console.log('CTRL + S');
        }
        });
}

function saveEssayHandler(){
    let popup=displayProcessing();

    var essayContent = document.getElementById("essayContent");
    var essayTitle = document.getElementById("essayTitle");

            // Get the text inside the div
    var essayContent = essayContent.innerHTML;
    essayContent=essayContent.replace(/<div>/g, "\n")
    essayContent=essayContent.replace(/<\/div>/g, "")
    var essayTitle = essayTitle.textContent || essayTitle.innerText;

    // essayContent.replace(/<div>/g, "\n");
    // essayContent.replace(/<\/div>/g, "");
            // Log the text to the console
    console.log(essayContent);
    $.ajax({ 
        url: '/writingActivity1/save', 
        type: 'POST', 
        data: { 'essayContent': essayContent, 'essayTitle':essayTitle }, 
        success: function(FlaskResponse) { 
            console.log(FlaskResponse['saveStatus']);
            if (FlaskResponse['saveStatus'] == true) {
                // Create a popup element
                displaySuccess(popup,"essay saved");
            }
            else{
                displayFailed(popup,"Failed to save");
            }
        }, 
        error: function(error) { 
            console.log(error); 
        } 
    }); 
}

function finalizeEssay(){
    var finalizeButton = document.getElementById("finalizeButton");
    finalizeButton.addEventListener("click", function() {
        let popup=displayProcessing();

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
            success: function(FlaskResponse) { 
                console.log(FlaskResponse['finalizeStatus']);
                if (FlaskResponse['finalizeStatus'] == true) {
                    // Create a popup element
                    displaySuccess(popup,"finalized");
                    window.location.href = "/";
                }
                else{
                    displayFailed(popup,"Failed");
                }
            }, 
            error: function(error) { 
                console.log(error); 
            } 
        });
    });
}


function displayProcessing(){
    let popup = document.createElement('div');
    popup.className='process-popup'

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
                essayCover.style.background="linear-gradient(180deg,rgba(0, 0, 0, 0.32), rgba(0, 0, 0, 0.55)), url(/cmphotos/"+newCoverPhoto+")";
                essayCover.style.backgroundSize = "cover";
                essayCover.style.backgroundRepeat = "no-repeat";
                essayCover.style.backgroundPosition = "center";

                const photoViewingWindowBody=document.getElementById("photoViewingWindowBody")
                fetch("/writingActivity1/photoViewingWindowHandler",{method:"GET"})
                .then(response=>{return response.text();})
                .then(html=>{photoViewingWindowBody.innerHTML=html;}); 
            }

        })
    });
}

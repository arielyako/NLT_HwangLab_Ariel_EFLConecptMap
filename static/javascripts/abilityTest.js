var submitButton;
var essayWritingBody;
var essayContent;
var strikeCountdown = 15;
var testInterval={ value: null };;
var leavingPageInterval={ value: null };
var essayContentReady=false;
var documentTitle;

var leaveFromSubmit=false;

function submitTest() {
    submitButtonLoading = buttonLoadingState(submitButton);
    
    essayWritingBody.contentEditable=false;
    clearInterval(testInterval.value);
    if(!essayContentReady){
        essayContent=getCleanEssayContent(essayWritingBody);
        essayContentReady=true;
    }

    console.log(essayContent);

    $.ajax({
        url: window.location.href + "/submit",
        type: "POST",
        data: {"essayContent":essayContent},
        success: function () {
            leaveFromSubmit=true;
            buttonFinishLoadingState(submitButtonLoading, true);
            notify("submit success","bg-success text-white");
            setTimeout(function(){
                window.location.replace("/");
            },100);
        },
        error: function (jqXHR) {
            leaveFromSubmit=false;
            buttonFinishLoadingState(submitButtonLoading, false);
            notify("failed to save essay: "+jqXHR.responseText,"bg-danger text-white");
        },
        complete: function () {

        }
    });
}

function displayTimer(minutes, seconds) {
    const display = document.getElementById('timer');
    display.textContent = minutes + ":" + seconds;
}

function displayStrikeTimer(minutes, seconds) {
    strikeCountdown = minutes * 60 + seconds;
    document.title=minutes+":"+seconds+" come back before this countdown ends";
    console.log("leaveCount"+strikeCountdown);
}

function startCountdown(duration, intervalRef, midFunction, finishFunction) {
    let timer = duration, minutes, seconds;
    intervalRef.value = setInterval(function () {
        minutes = parseInt(timer / 60, 10);
        seconds = parseInt(timer % 60, 10);

        minutes = minutes < 10 ? "0" + minutes : minutes;
        seconds = seconds < 10 ? "0" + seconds : seconds;

        midFunction(minutes, seconds);

        if (--timer < 0) {
            clearInterval(intervalRef.value);
            // Action to perform after countdown ends
            finishFunction();
        }
    }, 1000);
}

function loadTestMaterials(){
    $.ajax({
        url:window.location.href+"/getWritingPrompt",
        type:"GET",
        success:function(response){
            console.log(response);
            let photos=response["photos"];
            let instruction=response["instruction"]
            let timeLimit=response["timeLimit"];

            createCarousel(photos);

            document.getElementById("writingPromptContainer").textContent=instruction;

            startCountdown(timeLimit, testInterval, displayTimer, function () {
                notify("time's up");
                submitTest();
            });

        },
        error:function(jqXHR){
            notify("there is something wrong when loading the test materials. Let the teacher see this: "+jqXHR.responseText);
        },
        complete:function(){

        }
    })
}

window.onload = function () {

};

document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
        if(strikeCountdown>0){
            startCountdown(strikeCountdown, leavingPageInterval, displayStrikeTimer, function () {
                alert("you have exceeded the time leaving");
                clearInterval(testInterval.value);
                submitTest();
            });
        }
    } else {
        clearInterval(leavingPageInterval.value);
        document.title=documentTitle;
    }
});

function countWords() {
    var allWords=0;
    var textContainer = essayWritingBody;
    
    var paragraphs=textContainer.childNodes;
    
    let count=0;
    for(let paragraph of paragraphs){
        let text=paragraph.textContent;
        let words = text.trim().split(" ");
        let nonEmptyWords = words.filter(function(str) { return str != "" });
        count = nonEmptyWords.length;
        allWords=allWords+count;
    }

    numWordsOfEssayContent=allWords;

    document.getElementById('wordCount').innerHTML = allWords;
}

document.addEventListener("DOMContentLoaded", () => {
    loadTestMaterials();
    submitButton=document.getElementById("submitButton");
    essayWritingBody=document.getElementById("essayWritingBody");
    documentTitle=document.title;

    submitButton.addEventListener("click",submitTest);

    try{essayWritingBody.addEventListener("input",function(){
        countWords();
        if(essayWritingBody.innerHTML==null||essayWritingBody.innerHTML==""){
            let p=document.createElement("p");
            p.className="essay-paragraph p-3 rounded-4 border";
            p.setAttribute("placeholder","start writing here...");
            essayWritingBody.appendChild(p);
            p.focus();
         }
    });} catch(error){
        notify("word counter error, sending error report to the server...");
        $.ajax({
            url:"/frontEndErrorCatcher",
            type:"post",
            data:{"message":error},
            success:function(){
                notify("error message received");
            },
            error:function(jqXHR){
                notify("failed to send error message");
            }
        })
    }
});

document.addEventListener("paste",function(event){event.preventDefault();});
document.addEventListener('keydown', function(event) {
    if (event.ctrlKey && event.key === 's') {
        event.preventDefault(); // Prevent the default save action
        // submitTest(); // Call your submitTest function
    }
});

window.addEventListener('beforeunload', function (e) {
    if(!leaveFromSubmit){
        var confirmationMessage = 'Are you sure you want to leave? Your answer will not be recorded and you need to redo your work.';
        e.returnValue = confirmationMessage; // For most browsers
        return confirmationMessage; // For some older browsers
    }
});

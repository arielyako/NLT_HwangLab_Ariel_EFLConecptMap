function notify(message,background="bg-body-tertiary",autoHide=true){
    let notification = document.createElement('div');
    notification.className="toast p-3 "+background;
    notification.setAttribute('role', 'alert');
    notification.setAttribute('aria-live', 'assertive');
    notification.setAttribute('aria-atomic', 'true');
    let dflex=document.createElement('div');
    dflex.className="d-flex"
    let toastBody=document.createElement('div');
    toastBody.innerHTML=message;
    let closeButton=document.createElement('button');
    closeButton.className="btn-close me-2 m-auto"; closeButton.setAttribute("data-bs-dismiss","toast"); closeButton.setAttribute("aria-label","Close");
    dflex.appendChild(toastBody); dflex.appendChild(closeButton);
    notification.appendChild(dflex);

    toastContainer=document.getElementById("toastContainer")
    toastContainer.appendChild(notification)
    let notificationToast=bootstrap.Toast.getOrCreateInstance(notification,{ autohide: autoHide })
    notificationToast.show();

    return notificationToast;
}

function toggleTheme(){
    var darkModeSwitch = document.getElementById("darkModeSwitch");
    var theme="light";
        // Add a click event listener to the button
        darkModeSwitch.addEventListener("change", function(event) {
            if(darkModeSwitch.checked){
                theme="dark";
            }
            else{
                theme="light";
            }

            localStorage.setItem("theme",theme);
            document.documentElement.setAttribute('data-bs-theme', theme);
            console.log(theme);
    });
}

function setTheme(){
    //assign the theme from local storage
    var theme=localStorage.getItem("theme");

    //if they can't find a theme being set
    if(theme==null){
        //set to default by user
        if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            theme="dark";
        }
        else{
            theme="light";
        }
    }

    //match the theme switcher
    var darkModeSwitch = document.getElementById("darkModeSwitch");
    document.documentElement.setAttribute('data-bs-theme', theme);
    switch(theme){
        case "dark":
            darkModeSwitch.checked=true;
            break;
        case "light":
            darkModeSwitch.checked=false;
            break;
    }
}

function getRealName(container){
    var realNameContainer=document.getElementById(container);
    var realName=localStorage.getItem("realName");
    realNameContainer.innerText=realName;
}

function buttonLoadingState(button){
    button.disabled=true;
    let buttonContent=button.innerHTML;
    button.innerHTML=`<div class="spinner-border spinner-border-sm" role="status"> <span class="visually-hidden">Loading...</span> </div>`;

    return {"button":button,"buttonContent":buttonContent}
}

function buttonFinishLoadingState(buttonLoading,buttonStateAfterLoading){
    let button=buttonLoading["button"];
    let buttonContent=buttonLoading["buttonContent"];

    button.disabled=buttonStateAfterLoading;
    button.innerHTML=buttonContent;
}

function getCleanEssayContent(essayContent){
    var essayContentCleaned=[];
    essayContent.childNodes.forEach(function(p){
        essayContentCleaned.push(p.textContent.trim());
    });
    essayContentCleaned=essayContentCleaned.join("\n");

    return essayContentCleaned;
}
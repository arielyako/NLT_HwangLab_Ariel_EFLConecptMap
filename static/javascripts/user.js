function login(){
    var loginForm=document.getElementById("username");
    var mainContainer=document.getElementById("mainContainer");
    var loginContainer=document.getElementById("loginContainer");

    loginForm.addEventListener("keyup", function(event) {
        // Number 13 is the "Enter" key on the keyboard
        if (event.key === "Enter") {
            // Cancel the default action, if needed
            event.preventDefault();
            // Trigger the button element with a click
            var userKey = loginForm.value;

            loginContainer.classList.add("d-none");
            document.getElementById("errorMessage").classList.add("d-none");

            var loadingDiv=document.createElement("div");
            loadingDiv.className="d-flex justify-content-center text-white";
            loadingDiv.innerHTML=`
            <div class="spinner-border" role="status">
            </div><span> Logging in</span>`;

            mainContainer.appendChild(loadingDiv);

            $.ajax({
                url:window.location.origin + window.location.pathname+"/submit",
                type:"POST",
                data:{"userKey":userKey},
                xhrFields: { withCredentials: true },
                success:function(response){
                    console.log(response);
                    var loggedIn = response["loggedIn"];
                    if(loggedIn){
                        localStorage.setItem("realName",response["realName"]);
                        // Get the current URL
                        let currentUrl = window.location.href;

                        // Remove the last segment of the path
                        let newUrl = currentUrl.substring(0, currentUrl.lastIndexOf('/') + 1);
                        window.location.replace(newUrl);
                    }
                    else{
                        message=["user key not found. Please try another user key!","If you forgot your user key, please contact the teacher"]
                        renderErrorMessage(message);
                    }
                },
                error:function(jqXHR){
                    message=["There is some problem with the login system","let the teacher see this message: "+jqXHR.responseText];
                    renderErrorMessage(message);
                },
                complete:function(){
                    loginContainer.classList.remove("d-none");
                    loadingDiv.remove();
                }
            });
        }
    });
    
}

function renderErrorMessage(message){
    // var mainContainer=document.getElementById("mainContainer");

    // let div = document.createElement('div');
    // div.className = 'rounded-4 bg-danger bg-gradient text-white p-3 px-5 d-flex flex-column align-items-center mt-4 mx-2 mx-md-0';

    // let i = document.createElement('i');
    // i.className = 'bi bi-exclamation-triangle-fill fs-2';
    // div.appendChild(i);

    // let p1 = document.createElement('p');
    // p1.className = 'm-0 fs-4 fw-semibold';
    // p1.textContent = message[0];
    // div.appendChild(p1);

    // let p2 = document.createElement('p');
    // p2.className = 'fw-light';
    // p2.textContent = message[1];
    // div.appendChild(p2);

    // mainContainer.appendChild(div);

    var errorMessage=document.getElementById("errorMessage");
    var message1=document.getElementById("message1");
    var message2=document.getElementById("message2");

    errorMessage.classList.remove("d-none");
    message1.innerText=message[0];
    message2.innerText=message[1];

}

function showPasswordToggle(){
    var showPasswordToggleButton=document.getElementById("showPasswordToggle");
    var loginForm=document.getElementById("username");

    var icon=document.getElementById("buttonIcon");
    console.log(icon);

    showPasswordToggleButton.addEventListener("click",function(){
        var loginFormType=loginForm.type;

        switch(loginFormType){
            case "password": 
                loginForm.type="text";
                icon.className="bi bi-eye-slash";
                break;
            case "text":
                loginForm.type="password";
                icon.className="bi bi-eye";
                break;
        }
            
        
    })
}
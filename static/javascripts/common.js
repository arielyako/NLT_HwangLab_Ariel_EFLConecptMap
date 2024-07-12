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


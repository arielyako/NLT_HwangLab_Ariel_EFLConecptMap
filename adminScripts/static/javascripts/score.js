function submitEssayScore(requestURL){
    let ta=document.getElementById("ta");
    let cc=document.getElementById("cc");
    let lr=document.getElementById("lr");
    let gr=document.getElementById("gr");

    var submitButton=document.getElementById("submitButton");
    submitButton.addEventListener("click",function(){
        let submitButtonInner=submitButton.innerHTML;
        $.ajax({
            url:requestURL,
            type:"POST",
            data:{},
            success:function(){
                
            }

        })
    });
}
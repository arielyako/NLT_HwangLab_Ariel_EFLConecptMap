function createCarouselItems(idx,photo){
    var carouselItem=document.createElement("div");
    carouselItem.className="carousel-item w-100 h-100";
    if(idx==0){
        carouselItem.classList.add("active");
    }

    var image=document.createElement("img");
    image.className="w-100 h-100 object-fit-contain rounded-4";
    image.src="/cmphotos/"+photo["photoDirectory"];

    carouselItem.appendChild(image);

    return carouselItem;
}

function createThumbnail(idx,photo){
    var button=document.createElement("button");
    
    button.className="btn p-0 rounded-3 w-auto opacity-50";


    var image=document.createElement("img");
    image.style.height=image.style.width="100px";
    image.className="object-fit-cover rounded-3";
    
    image.src="/cmphotos/"+photo["photoDirectory"];

    button.setAttribute("data-bs-target","#photoCarousel");
    button.setAttribute("data-bs-slide-to",idx)
    button.appendChild(image);

    if(idx==0){
        button.classList.add("opacity-100");
        button.setAttribute("aria-current",true);
    }

    return button;
}

//this is the main function that should be called when wanting to create photo
function createCarousel(photos,albumTitle=null){

    var carouselInner=document.getElementById("carouselInner");
    var imageListContainer=document.getElementById("imageListContainer");
    var captionContainer=document.getElementById("captionContainer");
    var albumTitleContainer=document.getElementById("albumTitleContainer");

    carouselInner.innerHTML="";
    imageListContainer.innerHTML="";
    captionContainer.innerHTML="";
    
    let captions=[];
    let thumbs=[];
    let idx=0;
    for(let photoID in photos){
        let thumb=createThumbnail(idx,photos[photoID]);
        imageListContainer.appendChild(thumb);
        thumbs.push(thumb);
        carouselItem=createCarouselItems(idx,photos[photoID]);
        carouselInner.appendChild(carouselItem);
        
        let photoDescription_byStudent=photos[photoID]["photoDescription_byStudent"] || null;
        let photoDescription_byModel=photos[photoID]["photoDescription_byModel"];

        if(photoDescription_byStudent!==null&&photoDescription_byStudent.trim()!==""){
            captions.push(photoDescription_byStudent);
        }
        else{
            captions.push(photoDescription_byModel);
        }
        // captions.push(photos[photoID]["caption"]);

        if(idx==0){
            captionContainer.innerText=captions[0];
        }
        idx++;
    }

    if(albumTitleContainer!==null&&albumTitle!==null){
        albumTitleContainer.innerText=albumTitle;
    }

    document.getElementById("photoCarousel").addEventListener("slide.bs.carousel",function(event){
        let currentPhoto=event.to;
        let previousPhoto=event.from;

        thumbs[currentPhoto].classList.add("opacity-100");
        thumbs[previousPhoto].classList.remove("opacity-100");

        captionContainer.innerText=captions[currentPhoto];

    });
}
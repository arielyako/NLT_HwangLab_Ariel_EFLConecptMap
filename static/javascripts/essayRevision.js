function createParagraphScaffolding(){
    let mainDiv = document.createElement('div');
    mainDiv.className = 'shadow-sm rounded-4 bg-highliter';

    // Create the scaffolding-header div
    let headerDiv = document.createElement('div');
    headerDiv.className = 'scaffolding-header rounded-4 rounded-bottom-0 p-1 ps-3 pt-3';

    // Create the h6 element
    let h6 = document.createElement('h6');
    h6.textContent = 'scaffolding header';

    // Append the h6 to the header div
    headerDiv.appendChild(h6);

    // Create the paragraph
    let paragraph = document.createElement('p');
    paragraph.contentEditable = 'plaintext-only';
    paragraph.className = 'essay-paragraph p-3';
    paragraph.textContent = 'type the paragraph here...'; // Set initial placeholder text
    paragraph.style.color = '#888'; // Set initial placeholder text color

    paragraph.addEventListener("focus",function(){
        if (this.textContent === 'type the paragraph here...') { // If it's the placeholder
            this.textContent = ''; // Clear the placeholder
            this.style.removeProperty("color"); // Reset the color
        }
        headerDiv.style.backgroundImage="linear-gradient(140deg, rgba(144, 243, 254, 0.432) 0%, rgba(154, 115, 181, 0.205) 44%, rgba(0,0,0,0) 100%)";
        renderNotes();
    });

    paragraph.addEventListener("blur",function(){
        if (this.textContent === '') { // If nothing was entered
            this.textContent = 'type the paragraph here...'; // Reset the placeholder
            this.style.color = '#888'; // Reset the color
        }
        headerDiv.style.backgroundImage="";
    });

    // Append the header and paragraph to the main div
    mainDiv.appendChild(headerDiv);
    mainDiv.appendChild(paragraph);

    return mainDiv
}


function renderNotes(){
    let mainDiv = document.createElement('div');
    mainDiv.className = 'shadow-sm rounded-4';
}

function createNoteCheck(){

}

function loadParagraphScaffolding(){
    var container=document.getElementById("essayWritingArea");
    //create loading state
    
    for(let i=0;i<=4;i++){
        let paragraphDiv=createParagraphScaffolding();
        container.append(paragraphDiv);
    }

}

function loadRevisedEssay(){

}

function selectDraft(){

}
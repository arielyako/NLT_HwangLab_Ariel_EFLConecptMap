


function getCheckedCheckboxValues(filterCheckboxList) {
    let checkedValues = [];
    filterCheckboxList.forEach(checkbox => {
        if (checkbox.checked) {
            checkedValues.push(checkbox.value);
        }
    });
    return checkedValues;
}

function renderCheckBoxFilter(renderFunction, filterText, filterName, options){
    let filterCheckboxList=[];
    let optionFilterContainer=document.createElement("div");
    optionFilterContainer.className="";

    let span=document.createElement("span");
    span.innerText=filterText;
    optionFilterContainer.appendChild(span);


    for(let option in options){

        // Create the checkbox input element
        let checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.className = 'btn-check';
        checkbox.id = option;
        checkbox.autocomplete = 'off';
        checkbox.value=options[option];
        checkbox.checked=true;

        filterCheckboxList.push(checkbox);

        // Create the label element
        let label = document.createElement('label');
        label.className = 'btn btn-outline-success';
        label.htmlFor = option;
        label.textContent = option;

        checkbox.addEventListener("change",function(){
            console.log(activeFilter);
            activeFilter[filterName]=getCheckedCheckboxValues(filterCheckboxList);
            renderFunction.apply(null,[activeFilter]);
        });

        optionFilterContainer.appendChild(checkbox);
        optionFilterContainer.appendChild(label);
    }
    
    let deselectAllButton=document.createElement("button");
    let selectAllButton=document.createElement("button");

    deselectAllButton.className="btn btn-secondary";
    selectAllButton.className="btn btn-primary";
    deselectAllButton.innerText="deselect all";
    selectAllButton.innerText="select all";

    deselectAllButton.addEventListener("click",function(){
        filterCheckboxList.forEach(checkbox => {
            checkbox.checked=false;
        });
        activeFilter[filterName]=[];
        renderFunction.apply(null,[activeFilter]);
    });

    selectAllButton.addEventListener("click",function(){
        filterCheckboxList.forEach(checkbox => {
            checkbox.checked=true;
        });
        delete activeFilter[filterName];
        renderFunction(activeFilter);
    });

    optionFilterContainer.appendChild(deselectAllButton);
    optionFilterContainer.appendChild(selectAllButton);

    filterContainer.appendChild(optionFilterContainer);
    
}

function getActiveFilterType(filterType,activeFilter){
    let activeCertainFilter;

    if(filterType in activeFilter){
        activeCertainFilter=activeFilter[filterType];
        activeCertainFilter=JSON.stringify(activeCertainFilter);
    }
    else{
        activeCertainFilter=null;
    }

    return activeCertainFilter;
}
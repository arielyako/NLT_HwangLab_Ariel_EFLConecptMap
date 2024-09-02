
var groupFilters=[]

var classGroup={
    1:"12a",
    2:"12b",
    3:"12c",
    4:"12d",
    5:"12e",
    6:"12f",
    7:"12g",
}

function getCheckedCheckboxValues() {
    let checkedValues = [];
    groupFilters.forEach(checkbox => {
        if (checkbox.checked) {
            checkedValues.push(parseInt(checkbox.value));
        }
    });
    return checkedValues;
}

function renderUserGroupFilter(renderFunction){
    let userGroupFilterContainer=document.createElement("div");
    userGroupFilterContainer.className="";

    let span=document.createElement("span");
    span.innerText="filter by class";
    userGroupFilterContainer.appendChild(span);


    for(let userGroup in classGroup){

        // Create the checkbox input element
        let checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.className = 'btn-check';
        checkbox.id = classGroup[userGroup];
        checkbox.autocomplete = 'off';
        checkbox.value=parseInt(userGroup);
        checkbox.checked=true;

        groupFilters.push(checkbox);

        // Create the label element
        let label = document.createElement('label');
        label.className = 'btn btn-outline-success';
        label.htmlFor = classGroup[userGroup];
        label.textContent = classGroup[userGroup].toUpperCase();

        checkbox.addEventListener("change",function(){
            console.log(activeFilter);
            activeFilter['userGroup']=getCheckedCheckboxValues();
            renderFunction.apply(null,[activeFilter['userGroup']]);
        });

        userGroupFilterContainer.appendChild(checkbox);
        userGroupFilterContainer.appendChild(label);
    }
    
    let deselectAllButton=document.createElement("button");
    let selectAllButton=document.createElement("button");

    deselectAllButton.className="btn btn-secondary";
    selectAllButton.className="btn btn-primary";
    deselectAllButton.innerText="deselect all";
    selectAllButton.innerText="select all";

    deselectAllButton.addEventListener("click",function(){
        groupFilters.forEach(checkbox => {
            checkbox.checked=false;
        });
        renderFunction.apply(null,[[]]);
    });

    selectAllButton.addEventListener("click",function(){
        groupFilters.forEach(checkbox => {
            checkbox.checked=true;
        });
        activeFilter['userGroup']=null;
        renderFunction();
    });

    userGroupFilterContainer.appendChild(deselectAllButton);
    userGroupFilterContainer.appendChild(selectAllButton);

    filterContainer.appendChild(userGroupFilterContainer);
    
}
function createWritingTable(writingStatusData){

    // Create the table element
    let table = document.createElement('table');
    table.className = 'table';

    // Create the table head
    let thead = document.createElement('thead');
    let headerRow = document.createElement('tr');
    headerRow.className="sticky-top";
    let headers = ['student', 'essay', 'draft: finalized','concept map','revision','revision:finalized'];

    headers.forEach(headerText => {
        let th = document.createElement('th');
        th.scope = 'col';
        th.textContent = headerText;
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);

    // Create the table body
    let tbody = document.createElement('tbody');

    for(let writingDatum of writingStatusData ?? []){
        let row = document.createElement('tr');

        let studentColumn=document.createElement('td');
        let username=writingDatum["username"];
        studentColumn.textContent=username;
        row.appendChild(studentColumn);

        let columns = ['allEssay', 'finCount','mapCount','revisionWorkingCount','revisionFinishedCount'];

        columns.forEach(col => {
            let tableColumn=document.createElement('td');
            let colText=parseInt(writingDatum[col]);

            tableColumn.textContent=colText;
            tableColumn.className=giveTextColorCode(colText);
            row.appendChild(tableColumn);
        });
        tbody.appendChild(row);
    }

    // Append the head and body to the table
    table.appendChild(thead);
    table.appendChild(tbody);

    // Append the table to the DOM
    return table
}

function giveTextColorCode(count){
    if(count==0){return "text-secondary";}
    else if(count==1){return "text-success";}
    else if(count==2){return "text-info";}
    else if(count==3){return "text-primary";}
    else if(count>3){return "text-warning";}
}

function writingStatus(activeFilter){
    let activeUserGroups=getActiveFilterType("userGroup",activeFilter);
    
    const currentUrl = window.location.href;
    // Extract the query parameters
    const urlParams = new URLSearchParams(window.location.search);
    // Add the query parameters to your AJAX request URL
    
    const requestUrl = `/teacher/writing/checkStatus/getData?${urlParams.toString()}`;

    console.log(requestUrl);

    dataContainer.innerHTML="";
    return $.ajax({
        url:requestUrl,
        type:"POST",
        data:{"userGroupFilter":activeUserGroups},
        success:function(response){
            console.log(response)
            dataContainer.innerHTML="";
            let writingTable=createWritingTable(response["studentWritingStatus"]);
            dataContainer.appendChild(writingTable);
        },
        error:function(){

        }
    })
}
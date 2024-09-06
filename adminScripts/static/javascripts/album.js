function createAlbumTable(albumStatusData){

    // Create the table element
    let table = document.createElement('table');
    table.className = 'table';

    // Create the table head
    let thead = document.createElement('thead');
    let headerRow = document.createElement('tr');
    headerRow.className="sticky-top";
    let headers = ['student', 'all album(s)', 'finished album(s)'];

    headers.forEach(headerText => {
        let th = document.createElement('th');
        th.scope = 'col';
        th.textContent = headerText;
        headerRow.appendChild(th);
    });
    thead.appendChild(headerRow);

    // Create the table body
    let tbody = document.createElement('tbody');

    for(let albumDatum of albumStatusData ?? []){
        let row = document.createElement('tr');

        let studentColumn=document.createElement('td');
        let allAlbumColumn=document.createElement('td');
        let finishedAlbumColumn=document.createElement('td');

        let username=albumDatum["username"];
        let workingCount=parseInt(albumDatum["workingCount"]);
        let goodCount=parseInt(albumDatum["goodCount"]);
        
        studentColumn.textContent=username;
        
        allAlbumColumn.textContent=workingCount;
        allAlbumColumn.className=giveTextColorCode(workingCount);
        
        finishedAlbumColumn.textContent=goodCount;
        finishedAlbumColumn.className=giveTextColorCode(goodCount);


        row.appendChild(studentColumn);
        row.appendChild(allAlbumColumn);
        row.appendChild(finishedAlbumColumn)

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
    else if(count==1){return "";}
    else if(count==2){return "text-primary";}
    else if(count==3){return "text-success";}
    else if(count>3){return "text-warning";}
}

function albumStatus(activeFilter){
    let activeUserGroups=getActiveFilterType("userGroup",activeFilter)

    dataContainer.innerHTML="";
    return $.ajax({
        url:"/teacher/album/checkStatus/getData",
        type:"POST",
        data:{"userGroupFilter":activeUserGroups},
        success:function(response){
            dataContainer.innerHTML="";
            let albumTable=createAlbumTable(response["studentAlbumStatus"]);
            dataContainer.appendChild(albumTable);
        },
        error:function(){

        }
    })
}
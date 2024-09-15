function treeGraphing(container,dataSource,expert=true,mapID=null){
    function countLeaves(node) {
        if (!node.children) {
            return 1;
        } else {
            var count = 0;
            if (node.children) {
                node.children.forEach(function(child) {
                    count += countLeaves(child);
                });
            }
            if (node._children) {
                node._children.forEach(function(child) {
                    count += countLeaves(child);
                });
            }
            return count;
        }
    }
    
    function darkenColor(color, percentage) {
        // Convert the color to RGB
        var r = parseInt(color.substr(1, 2), 16);
        var g = parseInt(color.substr(3, 2), 16);
        var b = parseInt(color.substr(5, 2), 16);

        // Convert RGB to HSL
        r /= 255, g /= 255, b /= 255;
        var max = Math.max(r, g, b), min = Math.min(r, g, b);
        var h, s, l = (max + min) / 2;

        if(max == min){
            h = s = 0; // achromatic
        } else {
            var d = max - min;
            s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
            switch(max){
                case r: h = (g - b) / d + (g < b ? 6 : 0); break;
                case g: h = (b - r) / d + 2; break;
                case b: h = (r - g) / d + 4; break;
            }
            h /= 6;
        }

        // Reduce the lightness
        l = l + percentage;
        if (l > 1) l = 1;
        if (l < 0) l = 0;

        // Convert HSL back to RGB
        var r, g, b;
        if(s == 0){
            r = g = b = l; // achromatic
        } else {
            function hue2rgb(p, q, t){
                if(t < 0) t += 1;
                if(t > 1) t -= 1;
                if(t < 1/6) return p + (q - p) * 6 * t;
                if(t < 1/2) return q;
                if(t < 2/3) return p + (q - p) * (2/3 - t) * 6;
                return p;
            }
            var q = l < 0.5 ? l * (1 + s) : l + s - l * s;
            var p = 2 * l - q;
            r = hue2rgb(p, q, h + 1/3);
            g = hue2rgb(p, q, h);
            b = hue2rgb(p, q, h - 1/3);
        }

        // Convert RGB back to hexadecimal
        r = Math.round(r * 255).toString(16);
        g = Math.round(g * 255).toString(16);
        b = Math.round(b * 255).toString(16);
        if (r.length < 2) r = "0" + r;
        if (g.length < 2) g = "0" + g;
        if (b.length < 2) b = "0" + b;

        return "#" + r + g + b;
    }

    function getColor(d) {
        if (d.data.color) return d.data.color;  // Use the color property of the data
        if (d.parent) return getColor(d.parent);  // Recursively check for color in parents
        return "#000000";  // Default color if no color is found
    }
    
    var margin = {top: 20, right: 90, bottom: 30, left: 140},
        width = 960 - margin.left - margin.right,
        height = 500 - margin.top - margin.bottom;
    // function zoom() {
    //     var scale = d3.event.scale,
    //         translation = d3.event.translate,
    //         tbound = -height * scale,
    //         bbound = height * scale,
    //         lbound = (-width + margin.left) * scale,
    //         rbound = (width- margin.right) * scale;
    //     // limit translation to thresholds
    //     translation = [
    //         Math.max(Math.min(translation[0], rbound), lbound),
    //         Math.max(Math.min(translation[1], bbound), tbound)
    //     ];
    //     d3.select(".drawarea")
    //         .attr("transform", "translate(" + translation + ")" +
    //             " scale(" + scale + ")");
    // }
    // var zoom = d3.zoom()
    //     .scaleExtent([0.1, 10])  // This control how much you can unzoom (x0.1) and zoom (x10)
    //     .on("zoom", function () {
    //         svg.attr("transform", d3.event.transform);
    //     });

    var svg = d3.select(container).append("svg")
        // .attr("width", width + margin.right + margin.left)
        // .attr("height", height + margin.top + margin.bottom)
        .attr("width", "100%")
        .attr("height", "100%")
        .call(d3.zoom().on("zoom", function () {
svg.attr("transform", d3.event.transform)
}))
        .style("overflow", "scroll")
        .append("g")
        .attr("class","drawarea")
        .append("g")
        .attr("transform", "translate("
            + margin.left + "," + margin.top + ")");

    var i = 0, duration = 750, root;

    width = d3.select(container).node().getBoundingClientRect().width - margin.left - margin.right;
    height = d3.select(container).node().getBoundingClientRect().height - margin.top - margin.bottom;

    var treemap = d3.tree().size([height, width]);

    root = d3.hierarchy(dataSource, function(d) { return d.children; });
    root.x0 = height/2;
    root.y0 = 0;

    // Collapse all nodes:
    root.each(function(d) {
        if (d.depth >= 1) {
            if (d.children) {
                d._children = d.children;
                d.children = null;
            }
        }
    });


    update(root);

    function update(source) {
        var treeData = treemap(root);
        var nodes = treeData.descendants(),
            links = treeData.descendants().slice(1);

        nodes.forEach(function(d){ 
            d.y = d.depth * 230;
        });

        var newHeight = height+countLeaves(root)*30;

        treemap = d3.tree().size([newHeight, width]);

        var node = svg.selectAll('g.node')
            .data(nodes, function(d) {return d.id || (d.id = ++i); });

        var nodeEnter = node.enter().append('g')
            .attr('class', 'node')
            .attr("transform", function(d) {
                return "translate(" + source.y0 + "," + source.x0 + ")";
            })
            .on('click', click);

        nodeEnter.append('circle')
            .attr('class', 'node')
            .attr('r', 1e-6)
            .style("fill", function(d) {
                return d._children ? "#00000" : "#000000";
            });

        nodeEnter.append('text')
            .attr("dy", ".35em")
            .attr("x", function(d) {
                return d.children || d._children ? -13 : 13;
            })
            .attr("text-anchor", function(d) {
                return d.children || d._children ? "end" : "start";
            })
            .style("fill","currentColor")
            // .style("fill", function(d) {
            //     var color = getColor(d)  // Use the color property of the data or the parent's color
            //     return darkenColor(color, 0.2);})
            .style("-webkit-user-select", "none")  // Chrome, Safari, Opera
            .style("-moz-user-select", "none")  // Firefox
            .style("-ms-user-select", "none")  // Internet Explorer 10+
            .style("user-select", "none")  // Standard syntax
            .text(function(d) { 
                var text = d.data.name;
                var maxLength = 20;  // Set your maximum length here
                if (text.length > maxLength) {
                    text = text.substring(0, maxLength) + '...';
                }
                return text;
            });

        var nodeUpdate = nodeEnter.merge(node);

        nodeUpdate.transition()
            .duration(duration)
            .attr("transform", function(d) { 
                return "translate(" + d.y + "," + d.x + ")";
            });

        nodeUpdate.select('circle.node')
            .attr('r', 10)
            .style("fill", getColor)
            .style("stroke", function(d) {
                var color = getColor(d)  // Use the color property of the data or the parent's color
                return darkenColor(color, 0.2);})
            .style("stroke-width", function(d) {
                return d._children || d.children ? "3px" : "0px";  // Adjust the border width if the node is collapsible
            })
            .attr('cursor', 'pointer');

        var nodeExit = node.exit().transition()
            .duration(duration)
            .attr("transform", function(d) {
                return "translate(" + source.y + "," + source.x + ")";
            })
            .remove();

        nodeExit.select('circle')
            .attr('r', 1e-6);

        nodeExit.select('text')
            .style('fill-opacity', 1e-6);
            

        var link = svg.selectAll('path.link')
            .data(links, function(d) { return d.id; });

        var linkEnter = link.enter().insert('path', "g")
            .attr("class", "link")
            .style("stroke", getColor)
            .style("fill","none")
            .style("stroke-width","2px")
            .attr('d', function(d){
                var o = {x: source.x0, y: source.y0}
                return diagonal(o, o)
            });

        var linkUpdate = linkEnter.merge(link);

        linkUpdate.transition()
            .duration(duration)
            .attr('d', function(d){ return diagonal(d, d.parent) });

        var linkExit = link.exit().transition()
            .duration(duration)
            .attr('d', function(d) {
                var o = {x: source.x, y: source.y}
                return diagonal(o, o)
            })
            .remove();

        nodes.forEach(function(d){
            d.x0 = d.x;
            d.y0 = d.y;
        });

        function diagonal(s, d) {
            path = `M ${s.y} ${s.x}
                    C ${(s.y + d.y) / 2} ${s.x},
                    ${(s.y + d.y) / 2} ${d.x},
                    ${d.y} ${d.x}`
            return path
        }

        // function click(d) {
        //     let nodeID=d.data['id'];
        //     if (d.children) { // if the node has children
        //         d._children = d.children; // move children to _children
        //         d.children = null; // remove reference to children
        //     } 
        //     else if (d._children) { // if the node has _children
        //         d.children = d._children; // move _children to children
        //         d._children = null; // remove reference to _children
        //         if (d.children) { // if the node now has children
        //             d.children.forEach(function(child) {
        //                 if (child.children) { // if a child has children
        //                     child._children = child.children; // move children to _children
        //                     child.children = null; // remove reference to children
                            
        //                 }
        //             });
        //         }
        //         clickListener(nodeID); //replace with function later
        //     }
        //     else{
        //         clickListener(nodeID);
        //     }
        //     update(d);
        // }
        function click(d) {

            let nodeInfo={
                "nodeID":d.data['id'],
                "nodeName":d.data["name"]
            };
            if (d.children) { // if the node has children
                d._children = d.children; // move children to _children
                d.children = null; // remove reference to children
            } 
            else if (d._children) { // if the node has _children
                d.children = d._children; // move _children to children
                d._children = null; // remove reference to _children
                if (d.children) { // if the node now has children
                    d.children.forEach(function(child) {
                        if (child.children) { // if a child has children
                            child._children = child.children; // move children to _children
                            child.children = null; // remove reference to children
                        }
                    });
                }
                clickListener(nodeInfo,expert,mapID); //replace with function later
            }
            else {
                clickListener(nodeInfo,expert,mapID);
            }
        
            update(d);
        }
        

        function clickListener(nodeInfo,expert,mapID){
            let nodeID=nodeInfo["nodeID"];
            let nodeName=nodeInfo["nodeName"];

            let loadingPlaceholder=`
                <p class="placeholder-glow"><span class="placeholder col-6 placeholder-lg"></span></p>
                <p class="placeholder-glow"><span class="placeholder col-5"></span> <span class="placeholder col-5"></span> <span class="placeholder col-6"></span> <span class="placeholder col-3"></span></p>
            `;

            var nodeInfoContainer=document.getElementById("nodeInfoContainer")
            nodeInfoContainer.innerHTML=loadingPlaceholder;


            if(expert){
                $.ajax({
                    url:window.location.pathname+"/getMapInfo",
                    type:"POST",
                    data:{"mapID":mapID,"nodeID":nodeID},
                    success: function(response) {
                        if ("nodeInfo" in response) {
                            var nodeInfo = response["nodeInfo"];
                            let appendedElement = `
                                <h5 class="mb-3 mt-3">${nodeName}</h5>
                                <p class="fs-6 text-justify">${nodeInfo}</p>
                            `;
                            nodeInfoContainer.innerHTML = appendedElement;
                        }

                        if ("missingAll" in response && response["missingAll"]){
                            let appendedElement = `
                                <h5 class="mb-3 mt-3">${nodeName}</h5>
                                <p class="fs-6 text-justify">system is still fixing...</p>
                            `;
                            nodeInfoContainer.innerHTML = appendedElement;
                            notify("something wrong, wait for the system to fix, you will get a notification later");
                            $.ajax({
                                url:"/ConceptMapInteractionAI/regenerateMapInfo",
                                type:"GET",
                                success:function(){
                                    notify("fix success, try to click the node again","bg-success text-white");
                                },
                                error:function(jqXHR){
                                    notify(jqXHR.responseText,"bg-danger text-white");
                                }

                            })
                        }
                    },
                    error: function(){
                        nodeInfoContainer.innerHTML=`
                            <div class="d-flex h-100 justify-content-center align-items-center">
                                <p class="text-center fs-4">Error happened. Please <kbd>Click</kbd> or <kbd>tap</kbd> on the <b>node</b> in expert map again to get GPT's suggestions to write your essay better</p>
                            </div>
                        `
                    }
                });
            }
            else{
                let appendedElement= `
                            <h5 class="mb-3 mt-3">${nodeName}</h5>
                            <p class="fs-6 text-justify text-secondary">this is concept from your essay. Suggestion is only available in the expert concept map</p>
                        `;
                nodeInfoContainer.innerHTML=appendedElement;
            }
            
        }
        // function click(d) {
        //     if (d.parent) {
        //         d.parent.children.forEach(function(element) {
        //             if (d !== element) {
        //                 collapse(element);
        //             }
        //         });
        //     }

        //     var children = (d.children)?d.children:d._children;
        //     if (d._children) {
        //         d.children = children;
        //         d._children = null;
        //     } else if (d.children) {
        //         d._children = children;
        //         d.children = null;
        //     }
        //     update(d);
        // }

        // // Collapse the node and all it's children
        // function collapse(d) {
        //     if(d.children) {
        //         d._children = d.children;
        //         d._children.forEach(collapse);
        //         d.children = null;
        //     }
        // }
    }
    
}
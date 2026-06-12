var map = L.map("map").setView([22.5488, 88.3522], 15);

var popup = L.popup();

// Add tile layer
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution:
    '&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>',
}).addTo(map);

// Add a feature group for the routes
var routeLayer = L.featureGroup().addTo(map);

function drawPath(coordinateArray) {
  // Cleans existing path in the layer
  routeLayer.clearLayers();

  var polyline = L.polyline(coordinateArray, { color: "blue" }).addTo(
    routeLayer,
  );

  //Zoom the map to fit whole route
  map.fitBounds(polyline.getBounds());
}

function repositionMarker(marker1, marker2, result) {
  var n = result.shortestPath.length;

  marker1 = activeMarkers[0];
  var currMarker1Pos = result.shortestPath[0];
  marker1.setLatLng(currMarker1Pos);

  marker2 = activeMarkers[1];
  var currMarker2Pos = result.shortestPath[n - 1];
  marker2.setLatLng(currMarker2Pos);
}

var marker;

var activeMarkers = [];

// handle click
map.on("click", (e) => {
  if (activeMarkers.length >= 2) return;

  console.log(e);

  marker = L.marker(e.latlng).addTo(map);

  //Attach directly to new marker instance
  marker.on("click", (event) => {
    map.removeLayer(event.target);

    //Clear any route layer (path) on the map when a marker in clicked
    routeLayer.clearLayers();

    // Drop the Marker which was clicked
    activeMarkers = activeMarkers.filter((m) => m !== event.target);
  });

  activeMarkers.push(marker);
});

async function sendLocation() {
  var url = "http://127.0.0.1:5000/path";
  var payload = {
    src: activeMarkers[0]._latlng,
    dest: activeMarkers[1]._latlng,
  };

  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  // Check if 404 error
  if (!response.ok) {
    throw new Error(`HTTP Error Status : ${response.status}`);
  }

  const result = await response.json();

  //Reposition the markers to correct Graph Nodes
  repositionMarker(activeMarkers[0], activeMarkers[1], result);

  //Draw the array
  drawPath(result.shortestPath);

  //Show the shortest route
  $("#route-distance").text(`${result.shortestDistance.toFixed(2)} meters`);
  $("#route-card").removeClass("hidden");

  console.log("Server Response : ", result);
}

// Event listener for clicking the button
$("#find-route-btn").click(() => {
  if (activeMarkers.length != 2) {
    alert(`Require 2 points exactly! Only have ${activeMarkers.length}.`);
  } else {
    sendLocation();
  }
});

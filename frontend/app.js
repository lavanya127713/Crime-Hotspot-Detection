const apiKeyInput = document.querySelector("#apiKey");
const loadMapButton = document.querySelector("#loadMap");
const findRoutesButton = document.querySelector("#findRoutes");
const useLocationButton = document.querySelector("#useLocation");
const sourceInput = document.querySelector("#source");
const destinationInput = document.querySelector("#destination");
const liveFeed = document.querySelector("#liveFeed");
const routeSummary = document.querySelector("#routeSummary");
const hotspotDetails = document.querySelector("#hotspotDetails");
const modelMetrics = document.querySelector("#modelMetrics");

let map;
let directionsService;
let geocoder;
let sourceAutocomplete;
let destinationAutocomplete;
let hotspotMarkers = [];
let liveMarkers = [];
let routeRenderers = [];
let liveLocationMarker;
let liveLocationCircle;
let liveLocation;
let mapReady = false;
let activeInfoWindow;

const colorMap = {
  green: "#1f9d55",
  yellow: "#f4b400",
  red: "#d93025",
};

const KARNATAKA_BOUNDS = {
  north: 18.45,
  south: 11.55,
  east: 78.65,
  west: 74.0,
};

loadMapButton.addEventListener("click", () => {
  const key = apiKeyInput.value.trim();
  if (!key) {
    alert("Paste your Google Maps API key first.");
    return;
  }

  if (window.google?.maps) {
    initializeMap();
    return;
  }

  const script = document.createElement("script");
  script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(key)}&libraries=places,geometry&callback=initializeMap`;
  script.async = true;
  script.defer = true;
  document.head.appendChild(script);
});

findRoutesButton.addEventListener("click", findRoutes);
useLocationButton.addEventListener("click", useLiveLocation);
sourceInput.addEventListener("input", () => {
  sourceInput.dataset.useLiveLocation = "false";
});
destinationInput.addEventListener("input", () => {
  destinationInput.dataset.useLiveLocation = "false";
});
window.initializeMap = initializeMap;

async function initializeMap() {
  if (mapReady) return;

  map = new google.maps.Map(document.querySelector("#map"), {
    center: { lat: 14.5204, lng: 75.7224 },
    zoom: 7,
    restriction: {
      latLngBounds: KARNATAKA_BOUNDS,
      strictBounds: false,
    },
    mapTypeControl: false,
    streetViewControl: false,
    fullscreenControl: true,
  });

  directionsService = new google.maps.DirectionsService();
  geocoder = new google.maps.Geocoder();
  setupAutocomplete();
  mapReady = true;
  findRoutesButton.disabled = false;
  useLocationButton.disabled = false;

  await loadHotspots();
  await loadModelMetrics();
  await updateLiveCrimes();
  window.setInterval(updateLiveCrimes, 6000);
}

function setupAutocomplete() {
  const options = {
    bounds: new google.maps.LatLngBounds(
      { lat: KARNATAKA_BOUNDS.south, lng: KARNATAKA_BOUNDS.west },
      { lat: KARNATAKA_BOUNDS.north, lng: KARNATAKA_BOUNDS.east },
    ),
    componentRestrictions: { country: "in" },
    fields: ["formatted_address", "geometry", "name"],
    strictBounds: false,
  };

  sourceAutocomplete = new google.maps.places.Autocomplete(sourceInput, options);
  destinationAutocomplete = new google.maps.places.Autocomplete(destinationInput, options);
}

async function loadHotspots() {
  const response = await fetch("/api/hotspots");
  const hotspots = await response.json();

  hotspotMarkers.forEach((marker) => marker.setMap(null));
  hotspotMarkers = hotspots.flatMap((spot) => {
    const center = { lat: spot.lat, lng: spot.lng };
    const circle = new google.maps.Circle({
      map,
      center,
      radius: 2300,
      fillColor: colorMap[spot.color],
      fillOpacity: 0.2,
      strokeColor: colorMap[spot.color],
      strokeOpacity: 0.75,
      strokeWeight: 2,
    });
    const pin = new google.maps.Marker({
      map,
      position: center,
      title: `${spot.level} risk - ${spot.taluk}, ${spot.district}`,
      icon: {
        path: google.maps.SymbolPath.CIRCLE,
        fillColor: colorMap[spot.color],
        fillOpacity: 1,
        strokeColor: "#ffffff",
        strokeWeight: 2,
        scale: 8,
      },
    });

    const info = new google.maps.InfoWindow({ content: hotspotInfoContent(spot) });

    const openInfo = () => {
      if (activeInfoWindow) activeInfoWindow.close();
      info.setPosition(center);
      info.open({ map });
      activeInfoWindow = info;
      hotspotDetails.innerHTML = hotspotInfoContent(spot);
    };

    circle.addListener("click", openInfo);
    circle.addListener("mouseover", openInfo);
    pin.addListener("click", openInfo);
    pin.addListener("mouseover", openInfo);
    return [circle, pin];
  });
}

async function loadModelMetrics() {
  const metrics = await fetch("/api/model-metrics").then((response) => response.json());
  modelMetrics.innerHTML = `
    <div><strong>${metrics.records}</strong><span>training records</span></div>
    <div><strong>${metrics.hotspots}</strong><span>hotspots</span></div>
    <div><strong>${metrics.estimatedAccuracy}%</strong><span>estimated accuracy</span></div>
  `;
}

function hotspotInfoContent(spot) {
  const details = (spot.details || [])
    .map(
      (item) => `
        <li>
          <strong>${escapeHtml(item.crime)}</strong>
          <span>${escapeHtml(item.description)}<br>${escapeHtml(item.taluk)}, ${escapeHtml(item.district)}</span>
        </li>
      `,
    )
    .join("");

  return `
    <div class="hotspot-info">
      <h3>${escapeHtml(spot.level)} Risk</h3>
      <p>${escapeHtml(spot.taluk)}, ${escapeHtml(spot.district)}</p>
      <p>${spot.incidents} incidents | Top crime: ${escapeHtml(spot.top_crime)} | Score: ${spot.risk_score}</p>
      <ul>${details}</ul>
    </div>
  `;
}

async function updateLiveCrimes() {
  if (!mapReady) return;
  const response = await fetch("/api/live-crimes");
  const crimes = await response.json();

  liveMarkers.forEach((marker) => marker.setMap(null));
  liveMarkers = crimes.map((crime) => {
    const marker = new google.maps.Marker({
      map,
      position: { lat: crime.lat, lng: crime.lng },
      title: crime.primaryType,
      icon: {
        path: google.maps.SymbolPath.CIRCLE,
        fillColor: crime.severity >= 4 ? colorMap.red : colorMap.yellow,
        fillOpacity: 1,
        strokeColor: "#ffffff",
        strokeWeight: 2,
        scale: 6,
      },
    });
    return marker;
  });

  liveFeed.innerHTML = crimes
    .map(
      (crime) => `
        <div class="feed-item">
          <strong>${crime.primaryType}</strong>
          <span>${crime.description} near ${crime.lat.toFixed(3)}, ${crime.lng.toFixed(3)}</span>
        </div>
      `,
    )
    .join("");
}

async function findRoutes() {
  const source = routeInputValue(sourceInput, sourceAutocomplete);
  const destination = routeInputValue(destinationInput, destinationAutocomplete);

  if (!source || !destination) {
    alert("Enter both source and destination.");
    return;
  }

  clearRoutes();
  routeSummary.innerHTML = `<div class="route-card"><strong>Finding route options...</strong><span>Google Maps is checking alternatives.</span></div>`;

  directionsService.route(
    {
      origin: source,
      destination,
      travelMode: google.maps.TravelMode.DRIVING,
      provideRouteAlternatives: true,
      region: "IN",
    },
    async (result, status) => {
      if (status !== "OK") {
        routeSummary.innerHTML = `<div class="route-card"><strong>Route failed</strong><span>${status}</span></div>`;
        return;
      }

      const scored = await Promise.all(
        result.routes.map(async (route, index) => {
          const leg = route.legs[0];
          const points = sampleRoutePoints(route.overview_path);
          const score = await fetch("/api/score-route", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ points }),
          }).then((res) => res.json());

          return {
            index,
            route,
            distanceMeters: leg.distance.value,
            duration: leg.duration.text,
            distance: leg.distance.text,
            ...score,
          };
        }),
      );

      renderRoutes(result, scored);
    },
  );
}

function routeInputValue(input, autocomplete) {
  const place = autocomplete?.getPlace?.();
  if (place?.geometry?.location && input.value.trim()) {
    return place.geometry.location;
  }

  if (input.dataset.useLiveLocation === "true" && liveLocation) {
    return liveLocation;
  }

  return input.value.trim();
}

function useLiveLocation() {
  if (!navigator.geolocation) {
    alert("Live location is not supported in this browser.");
    return;
  }

  navigator.geolocation.watchPosition(
    (position) => {
      liveLocation = {
        lat: position.coords.latitude,
        lng: position.coords.longitude,
      };
      sourceInput.value = "Current live location";
      sourceInput.dataset.useLiveLocation = "true";
      renderLiveLocation(position.coords.accuracy);
    },
    () => {
      alert("Location permission was blocked. Allow location access in the browser and try again.");
    },
    { enableHighAccuracy: true, maximumAge: 5000, timeout: 10000 },
  );
}

function renderLiveLocation(accuracy) {
  if (!liveLocationMarker) {
    liveLocationMarker = new google.maps.Marker({
      map,
      title: "Your live location",
      icon: {
        path: google.maps.SymbolPath.CIRCLE,
        fillColor: "#1f7a8c",
        fillOpacity: 1,
        strokeColor: "#ffffff",
        strokeWeight: 3,
        scale: 9,
      },
    });
  }

  if (!liveLocationCircle) {
    liveLocationCircle = new google.maps.Circle({
      map,
      fillColor: "#1f7a8c",
      fillOpacity: 0.12,
      strokeColor: "#1f7a8c",
      strokeOpacity: 0.4,
      strokeWeight: 1,
    });
  }

  liveLocationMarker.setPosition(liveLocation);
  liveLocationCircle.setCenter(liveLocation);
  liveLocationCircle.setRadius(Math.max(30, accuracy || 60));
  map.panTo(liveLocation);
}

function renderRoutes(result, scored) {
  const shortest = scored.reduce((best, route) => (route.distanceMeters < best.distanceMeters ? route : best), scored[0]);
  const safest = scored.reduce((best, route) => (route.risk < best.risk ? route : best), scored[0]);

  scored.forEach((item) => {
    const isSafest = item.index === safest.index;
    const isShortest = item.index === shortest.index;
    const renderer = new google.maps.DirectionsRenderer({
      map,
      directions: result,
      routeIndex: item.index,
      suppressMarkers: false,
      polylineOptions: {
        strokeColor: isSafest ? "#1f9d55" : isShortest ? "#1f7a8c" : "#7b8794",
        strokeOpacity: isSafest || isShortest ? 0.9 : 0.45,
        strokeWeight: isSafest || isShortest ? 7 : 5,
      },
    });
    routeRenderers.push(renderer);
  });

  routeSummary.innerHTML = scored
    .map((item) => {
      const labels = [
        item.index === shortest.index ? "Shortest" : "",
        item.index === safest.index ? "Safest" : "",
      ]
        .filter(Boolean)
        .join(" + ");

      return `
        <div class="route-card">
          <strong>Route ${item.index + 1}${labels ? `: ${labels}` : ""}</strong>
          <span>${item.distance}, ${item.duration} | Safety ${item.safetyScore}/100 | Risk ${item.risk}</span>
        </div>
      `;
    })
    .join("");
}

function sampleRoutePoints(path) {
  const interval = Math.max(1, Math.floor(path.length / 80));
  return path.filter((_, index) => index % interval === 0).map((point) => ({ lat: point.lat(), lng: point.lng() }));
}

function clearRoutes() {
  routeRenderers.forEach((renderer) => renderer.setMap(null));
  routeRenderers = [];
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

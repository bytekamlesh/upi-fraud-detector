// ── CONSTANTS ──────────────────────────────────────────────────────
const counts     = { ALLOW: 0, CHALLENGE: 0, BLOCK: 0 };
let totalSaved   = 0;
let popupTimer   = null;
let currentPin   = null;

const agentColor = {
  velocity:       "#0096C7",
  device:         "#9B5DE5",
  graph:          "#F4A261",
  behaviour:      "#E63946",
  time_pattern:   "#2D9348",
  amount_pattern: "#F9C74F"
};

const cityCoords = {
  "Jaipur":           [26.9124, 75.7873],
  "Mumbai":           [19.0760, 72.8777],
  "Delhi":            [28.6139, 77.2090],
  "Bangalore":        [12.9716, 77.5946],
  "Hyderabad":        [17.3850, 78.4867],
  "Lagos":            [6.5244,  3.3792],
  "Minsk":            [53.9045, 27.5615],
  "Unknown_Location": [20.5937, 78.9629],
};

const cityCounts = {
  Mumbai: 0, Delhi: 0, Jaipur: 0,
  Bangalore: 0, Hyderabad: 0, Unknown: 0
};

// ── CHART SETUP ────────────────────────────────────────────────────
const ctx = document.getElementById("riskChart").getContext("2d");
const riskData = {
  labels: [],
  datasets: [{
    label: "Risk Score",
    data: [],
    borderColor: "#E63946",
    backgroundColor: "rgba(230,57,70,0.1)",
    borderWidth: 2,
    pointRadius: 3,
    pointBackgroundColor: "#E63946",
    tension: 0.4,
    fill: true
  }]
};
const riskChart = new Chart(ctx, {
  type: "line",
  data: riskData,
  options: {
    animation: false,
    scales: {
      y: {
        min: 0, max: 100,
        ticks: { color: "#8899AA", font: { size: 10 } },
        grid:  { color: "#1e2e3e" }
      },
      x: {
        ticks: { color: "#8899AA", font: { size: 10 } },
        grid:  { color: "#1e2e3e" }
      }
    },
    plugins: { legend: { display: false } }
  }
});

// ── MAP SETUP ──────────────────────────────────────────────────────
const map = L.map("fraud-map", { zoomControl: false }).setView([22, 80], 4);
L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
  attribution: "©OpenStreetMap ©CartoDB",
  maxZoom: 10
}).addTo(map);

// ── FUNCTIONS ──────────────────────────────────────────────────────
function showFraudPopup(d) {
  document.getElementById("pop-amount").textContent =
    "₹" + d.amount.toLocaleString("en-IN", { maximumFractionDigits: 0 });
  document.getElementById("pop-detail").textContent =
    `${d.user}  ·  ${d.device}  ·  ${d.city}`;

  const popup = document.getElementById("fraud-popup");
  popup.style.display = "block";

  if (popupTimer) clearTimeout(popupTimer);
  popupTimer = setTimeout(() => { popup.style.display = "none"; }, 5000);
}

function dropMapPin(d) {
  const coords = cityCoords[d.city];
  if (!coords) return;

  if (currentPin) map.removeLayer(currentPin);

  const color = d.verdict === "BLOCK"     ? "#E63946" :
                d.verdict === "CHALLENGE" ? "#F4A261" : "#2D9348";

  currentPin = L.circleMarker(coords, {
    radius:      d.verdict === "BLOCK" ? 14 : 10,
    fillColor:   color,
    color:       color,
    weight:      2,
    opacity:     1,
    fillOpacity: 0.9
  }).addTo(map);

  currentPin.bindPopup(
    `<b style="color:${color}">${d.verdict}</b><br>
     ₹${Math.round(d.amount).toLocaleString("en-IN")}<br>
     ${d.user} · ${d.city}`
  ).openPopup();

  map.flyTo(coords, 5, { duration: 1.5 });
}

function updateCityStats(city) {
  const key = ["Mumbai", "Delhi", "Jaipur", "Bangalore", "Hyderabad"].includes(city)
    ? city : "Unknown";

  cityCounts[key]++;
  document.getElementById("count-" + key).textContent = cityCounts[key];

  const max = Math.max(...Object.values(cityCounts), 1);
  Object.keys(cityCounts).forEach(c => {
    const el = document.getElementById("bar-" + c);
    if (el) el.style.width = (cityCounts[c] / max * 100) + "%";
  });
}

function updateAgentBars(agentResults) {
  agentResults.forEach(a => {
    const bar   = document.getElementById("bar-"   + a.agent);
    const score = document.getElementById("score-" + a.agent);
    if (bar)   bar.style.width     = a.score + "%";
    if (score) score.textContent   = a.score;
  });
}

function updateOverallRisk(riskScore) {
  const color = riskScore >= 60 ? "#E63946" :
                riskScore >= 30 ? "#F4A261" : "#2D9348";
  const el = document.getElementById("overall-risk");
  el.textContent = riskScore;
  el.style.color = color;
}

function updateRiskChart(time, riskScore) {
  riskData.labels.push(time);
  riskData.datasets[0].data.push(riskScore);
  if (riskData.labels.length > 15) {
    riskData.labels.shift();
    riskData.datasets[0].data.shift();
  }
  riskChart.update();
}

function updateCounters(verdict, amount) {
  counts[verdict]++;
  const total = counts.ALLOW + counts.CHALLENGE + counts.BLOCK;

  document.getElementById("cnt-allow").textContent     = counts.ALLOW;
  document.getElementById("cnt-challenge").textContent = counts.CHALLENGE;
  document.getElementById("cnt-block").textContent     = counts.BLOCK;
  document.getElementById("cnt-total").textContent     = total;

  if (verdict === "BLOCK") {
    totalSaved += amount;
    document.getElementById("cnt-saved").textContent =
      "₹" + Math.round(totalSaved).toLocaleString("en-IN");
  }
}

function buildCard(d) {
  const pills = d.agent_results.map(a =>
    `<span class="pill">
       <span style="color:${agentColor[a.agent]}">${a.agent}</span>
       <strong>${a.score}</strong>
     </span>`
  ).join("");

  const barColor = d.risk_score >= 60 ? "#E63946" :
                   d.risk_score >= 30 ? "#F4A261" : "#2D9348";

  const card = document.createElement("div");
  card.className = `card ${d.verdict}`;
  card.innerHTML = `
    <div class="card-top">
      <div class="card-left">
        <strong>₹${d.amount.toLocaleString("en-IN", { maximumFractionDigits: 0 })} → ${d.recipient}</strong>
        <div class="meta">${d.user} · ${d.city} · ${d.device} · ${d.time}</div>
      </div>
      <span class="badge">${d.verdict}</span>
    </div>
    <div class="agents">${pills}</div>
    <div class="explain">${d.explanation}</div>
    <div class="risk-bar">
      <div class="risk-fill" style="width:${d.risk_score}%; background:${barColor}"></div>
    </div>`;
  return card;
}

function addCardToFeed(card) {
  const feed = document.getElementById("feed");
  if (feed.querySelector(".waiting")) feed.innerHTML = "";
  feed.insertBefore(card, feed.firstChild);
  while (feed.children.length > 12) feed.removeChild(feed.lastChild);
}

// ── WEBSOCKET ──────────────────────────────────────────────────────
const ws = new WebSocket("wss://upi-fraud-detector-osmn.onrender.com/ws");

ws.onopen = () => {
  document.getElementById("feed").innerHTML =
    '<div class="waiting">✅ Connected! Waiting for first transaction...</div>';
};

ws.onmessage = (event) => {
  const d = JSON.parse(event.data);

  updateCounters(d.verdict, d.amount);
  updateRiskChart(d.time, d.risk_score);
  updateAgentBars(d.agent_results);
  updateOverallRisk(d.risk_score);
  dropMapPin(d);
  updateCityStats(d.city);

  if (d.verdict === "BLOCK") showFraudPopup(d);

  addCardToFeed(buildCard(d));
};

ws.onerror = () => {
  document.getElementById("feed").innerHTML =
    '<div class="waiting">❌ Cannot connect. Make sure backend is running!</div>';
};

ws.onclose = () => {
  document.getElementById("feed").insertAdjacentHTML("afterbegin",
    '<div class="waiting" style="color:#E63946">🔌 Connection lost. Restart the backend.</div>');
};

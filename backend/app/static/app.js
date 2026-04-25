/**
 * MediSense AI — Frontend App Logic
 * Wires the API client to the HTML UI.
 */

/* ────────────────────────────────────────────────────────────
   BOOT — decide which shell to show on page load
──────────────────────────────────────────────────────────── */
document.addEventListener("DOMContentLoaded", () => {
  if (Auth.isLoggedIn()) {
    const user = Auth.currentUser();
    if (user) {
      document.getElementById("userGreeting").textContent =
        "Hello, " + user.username;
    }
    showAppShell();
    switchPage("dashboard");
    loadDashboard();
  } else {
    showLandingShell();
  }
});

/* ────────────────────────────────────────────────────────────
   SHELL SWITCHERS
──────────────────────────────────────────────────────────── */
function showLandingShell() {
  document.getElementById("landingShell").style.display = "";
  document.getElementById("authShell").style.display    = "none";
  document.getElementById("appShell").style.display     = "none";
}

function showAuthShell(type) {
  document.getElementById("landingShell").style.display = "none";
  document.getElementById("authShell").style.display    = "";
  document.getElementById("appShell").style.display     = "none";
  document.getElementById("loginCard").style.display    = type === "login"  ? "" : "none";
  document.getElementById("signupCard").style.display   = type === "signup" ? "" : "none";
}

function showAppShell() {
  document.getElementById("landingShell").style.display = "none";
  document.getElementById("authShell").style.display    = "none";
  document.getElementById("appShell").style.display     = "block";
}

/* ────────────────────────────────────────────────────────────
   AUTH ACTIONS
──────────────────────────────────────────────────────────── */
async function doLogin() {
  const email = document.getElementById("loginEmail").value.trim();
  const pass  = document.getElementById("loginPass").value;
  const btn   = document.getElementById("loginBtn");

  btn.textContent = "Signing in...";
  btn.disabled    = true;

  const r = await Auth.login(email, pass);

  btn.textContent = "Sign In";
  btn.disabled    = false;

  if (r.ok) {
    document.getElementById("userGreeting").textContent =
      "Hello, " + r.data.data.user.username;
    showAppShell();
    switchPage("dashboard");
    loadDashboard();
  } else {
    showFormError("loginError", r.data.error || "Login failed.");
  }
}

async function doSignup() {
  const username = document.getElementById("signupUser").value.trim();
  const email    = document.getElementById("signupEmail").value.trim();
  const password = document.getElementById("signupPass").value;
  const btn      = document.getElementById("signupBtn");

  btn.textContent = "Creating account...";
  btn.disabled    = true;

  const r = await Auth.signup(username, email, password);

  btn.textContent = "Create Account";
  btn.disabled    = false;

  if (r.ok) {
    document.getElementById("userGreeting").textContent =
      "Hello, " + r.data.data.user.username;
    showAppShell();
    switchPage("dashboard");
  } else {
    showFormError("signupError", r.data.error || "Signup failed.");
  }
}

function doLogout() {
  Auth.logout();
}

/* ────────────────────────────────────────────────────────────
   PAGE SWITCHING
──────────────────────────────────────────────────────────── */
function switchPage(name, btnEl) {
  document.querySelectorAll(".inner-page").forEach(p =>
    p.classList.remove("active")
  );
  document.querySelectorAll(".page-nav-btn").forEach(b =>
    b.classList.remove("active")
  );
  const page = document.getElementById("page-" + name);
  if (page) page.classList.add("active");

  // Highlight nav button
  if (btnEl) {
    btnEl.classList.add("active");
  } else {
    const btn = document.querySelector(`.page-nav-btn[data-page="${name}"]`);
    if (btn) btn.classList.add("active");
  }
}

/* ────────────────────────────────────────────────────────────
   DASHBOARD
──────────────────────────────────────────────────────────── */
async function loadDashboard() {
  const r = await Predict.history();
  if (!r.ok || !r.data.data.predictions.length) return;

  const latest = r.data.data.predictions[0];
  renderDashboardScores(latest.scores);
  document.getElementById("dashAiText").textContent =
    latest.ai_explanation || "";
}

function renderDashboardScores(scores) {
  const map = {
    diabetes: "dashDiabetes",
    heart:    "dashHeart",
    liver:    "dashLiver",
    kidney:   "dashKidney",
  };
  for (const [disease, elId] of Object.entries(map)) {
    const el = document.getElementById(elId);
    if (el) el.textContent = (scores[disease] || 0).toFixed(1) + "%";
  }
}

/* ────────────────────────────────────────────────────────────
   PREDICTION FORM
──────────────────────────────────────────────────────────── */
let _lastPredictionId = null;

async function runAnalysis() {
  const btn = document.getElementById("analyseBtn");
  btn.textContent = "Analysing...";
  btn.disabled    = true;

  // Collect all form inputs
  const form = document.getElementById("healthForm");
  const data = {};
  form.querySelectorAll("input, select").forEach(el => {
    if (el.name) data[el.name] = el.value;
  });

  const r = await Predict.runAll(data);

  btn.textContent = "Analyse My Health →";
  btn.disabled    = false;

  if (r.ok) {
    _lastPredictionId = r.data.data.prediction_id;
    renderResults(r.data.data);
    switchPage("results");
    document.querySelector('[data-page="results"]')?.classList.add("active");
  } else {
    alert(r.data.error || "Prediction failed. Please check your inputs.");
  }
}

/* ────────────────────────────────────────────────────────────
   RESULTS RENDERING
──────────────────────────────────────────────────────────── */
function renderResults(data) {
  const scores = data.scores || {};
  const shap   = data.shap   || {};

  const ids = {
    diabetes: ["rsDiabetesScore", "rsDiabetesBar", "rsDiabetesLabel"],
    heart:    ["rsHeartScore",    "rsHeartBar",    "rsHeartLabel"],
    liver:    ["rsLiverScore",    "rsLiverBar",    "rsLiverLabel"],
    kidney:   ["rsKidneyScore",   "rsKidneyBar",   "rsKidneyLabel"],
  };

  for (const [disease, [scoreId, barId, labelId]] of Object.entries(ids)) {
    const score = scores[disease] || 0;
    const label = riskLabel(score);
    const color = riskColor(score);

    const scoreEl = document.getElementById(scoreId);
    const barEl   = document.getElementById(barId);
    const labelEl = document.getElementById(labelId);

    if (scoreEl) { scoreEl.textContent = score.toFixed(1) + "%"; scoreEl.style.color = color; }
    if (barEl)   { barEl.style.width = score + "%"; barEl.style.background = color; }
    if (labelEl) { labelEl.textContent = label; labelEl.style.color = color; }
  }

  // AI explanation
  const aiEl = document.getElementById("rsAiText");
  if (aiEl) aiEl.textContent = data.ai_explanation || "";

  // SHAP chips
  const chipsEl = document.getElementById("rsShapChips");
  if (chipsEl) {
    chipsEl.innerHTML = "";
    const kidneyFactors = shap.kidney?.top_factors || [];
    kidneyFactors.forEach(f => {
      const chip = document.createElement("span");
      chip.className = "ai-chip";
      chip.textContent = f;
      chipsEl.appendChild(chip);
    });
  }

  // Store prediction id for report download
  window._lastPredId = _lastPredictionId;
}

/* ────────────────────────────────────────────────────────────
   REPORT DOWNLOAD
──────────────────────────────────────────────────────────── */
function downloadReport() {
  if (!window._lastPredId) {
    alert("Please run an analysis first.");
    return;
  }
  Report.download(window._lastPredId);
}

/* ────────────────────────────────────────────────────────────
   BOOKING
──────────────────────────────────────────────────────────── */
async function bookAppointment() {
  const doctor    = document.getElementById("docSelect").value;
  const date      = document.getElementById("bookDate").value;
  const time      = document.getElementById("bookTime").value;
  const notes     = document.getElementById("bookNotes").value;
  const specialty = doctor.split("—")[1]?.trim() || "";
  const conf      = document.getElementById("bookConfirm");

  if (!date) { showBookError("Please select a date."); return; }

  const r = await Booking.book(doctor, specialty, date, time, notes);

  if (r.ok) {
    conf.style.display  = "block";
    conf.style.color    = "var(--accent-green)";
    conf.textContent    =
      `✓ Confirmed with ${doctor.split("—")[0].trim()} on ${new Date(date).toDateString()}.`;
  } else {
    showBookError(r.data.error || "Booking failed.");
  }
}

/* ────────────────────────────────────────────────────────────
   HELPERS
──────────────────────────────────────────────────────────── */
function riskLabel(score) {
  if (score < 25) return "Very Low";
  if (score < 50) return "Low";
  if (score < 70) return "Moderate";
  if (score < 85) return "High";
  return "Very High";
}

function riskColor(score) {
  if (score < 25) return "var(--accent-green)";
  if (score < 50) return "var(--accent)";
  if (score < 70) return "var(--accent-amber)";
  return "var(--accent-red)";
}

function showFormError(elId, msg) {
  const el = document.getElementById(elId);
  if (el) { el.textContent = msg; el.style.display = "block"; }
}

function showBookError(msg) {
  const conf = document.getElementById("bookConfirm");
  conf.style.display = "block";
  conf.style.color   = "var(--accent-red)";
  conf.textContent   = "✗ " + msg;
}

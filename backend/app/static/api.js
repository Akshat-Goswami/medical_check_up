/**
 * MediSense AI — API Client
 * Centralises all fetch calls to the Flask backend.
 * Token is stored in localStorage and auto-attached to every request.
 */

const API_BASE = "/api";

function getToken() {
  return localStorage.getItem("ms_token");
}
function setToken(t) {
  localStorage.setItem("ms_token", t);
}
function clearToken() {
  localStorage.removeItem("ms_token");
  localStorage.removeItem("ms_user");
}

async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };
  const res = await fetch(API_BASE + path, { ...options, headers });
  const json = await res.json().catch(() => ({}));
  return { ok: res.ok, status: res.status, data: json };
}

// ── AUTH
const Auth = {
  async signup(username, email, password) {
    const r = await apiFetch("/auth/signup", {
      method: "POST",
      body: JSON.stringify({ username, email, password }),
    });
    if (r.ok) {
      setToken(r.data.data.token);
      localStorage.setItem("ms_user", JSON.stringify(r.data.data.user));
    }
    return r;
  },

  async login(email, password) {
    const r = await apiFetch("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    if (r.ok) {
      setToken(r.data.data.token);
      localStorage.setItem("ms_user", JSON.stringify(r.data.data.user));
    }
    return r;
  },

  logout() {
    clearToken();
    window.location.reload();
  },

  currentUser() {
    try {
      return JSON.parse(localStorage.getItem("ms_user"));
    } catch {
      return null;
    }
  },

  isLoggedIn() {
    return !!getToken();
  },
};

// ── PREDICTION
const Predict = {
  async runAll(formData) {
    return apiFetch("/predict/all", {
      method: "POST",
      body: JSON.stringify(formData),
    });
  },

  async history() {
    return apiFetch("/predict/history");
  },

  async get(id) {
    return apiFetch(`/predict/${id}`);
  },
};

// ── REPORT
const Report = {
  async download(predictionId) {
    const token = getToken();
    const res = await fetch(`${API_BASE}/report/generate`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ prediction_id: predictionId }),
    });
    if (!res.ok) {
      alert("Failed to generate report.");
      return;
    }
    const blob = await res.blob();
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement("a");
    a.href     = url;
    a.download = `medisense_report.pdf`;
    a.click();
    URL.revokeObjectURL(url);
  },
};

// ── BOOKING
const Booking = {
  async book(doctorName, speciality, date, time, notes) {
    return apiFetch("/appointment/book", {
      method: "POST",
      body: JSON.stringify({ doctor_name: doctorName, speciality, date, time, notes }),
    });
  },

  async list() {
    return apiFetch("/appointment/list");
  },

  async cancel(id) {
    return apiFetch(`/appointment/${id}`, { method: "DELETE" });
  },
};

(function () {
  "use strict";

  const THEMES = ["classic", "ocean", "sunset", "forest"];
  const RECENT_KEY = "recentProfiles";
  const DARK_KEY = "darkMode";
  const MAX_RECENT = 5;

  const form = document.getElementById("profile-form");
  const button = document.getElementById("generate");
  const errorEl = document.getElementById("error");
  const cardArea = document.getElementById("card-area");
  const cardActions = document.getElementById("card-actions");
  const bioEl = document.getElementById("bio");
  const bioCount = document.getElementById("bio-count");
  const recentPanel = document.getElementById("recent-panel");
  const recentList = document.getElementById("recent-list");
  const fields = ["name", "bio", "image_url", "theme"];
  let lastProfile = null;

  /* ---------- small storage helpers (storage can be unavailable) ---------- */
  function load(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (e) {
      return fallback;
    }
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* ignore */ }
  }

  /* ---------- dark mode ---------- */
  const darkToggle = document.getElementById("dark-toggle");
  function applyDark(on) {
    document.body.classList.toggle("dark", on);
    darkToggle.textContent = on ? "Light mode" : "Dark mode";
  }
  applyDark(load(DARK_KEY, false) === true);
  darkToggle.addEventListener("click", function () {
    const on = !document.body.classList.contains("dark");
    applyDark(on);
    save(DARK_KEY, on);
  });

  /* ---------- form helpers ---------- */
  bioEl.addEventListener("input", function () {
    bioCount.textContent = bioEl.value.length;
  });

  function clearErrors() {
    errorEl.textContent = "";
    errorEl.classList.add("d-none");
    fields.forEach(function (id) {
      document.getElementById(id).classList.remove("is-invalid");
    });
  }

  function showError(message, field) {
    errorEl.textContent = message; // textContent: always shown as plain text
    errorEl.classList.remove("d-none");
    if (field && document.getElementById(field)) {
      document.getElementById(field).classList.add("is-invalid");
    }
  }

  /* ---------- card (built ONLY from the server response) ---------- */
  function buildCard(profile) {
    cardArea.innerHTML = "";

    const card = document.createElement("div");
    card.className = "card profile-card";
    if (THEMES.indexOf(profile.theme) !== -1) {
      card.classList.add("theme-" + profile.theme);
    }

    const banner = document.createElement("div");
    banner.className = "banner";

    const body = document.createElement("div");
    body.className = "card-body";

    const img = document.createElement("img");
    img.className = "avatar";
    img.alt = "Profile picture of " + profile.name;
    img.src = profile.image_url;
    img.onerror = function () {
      const fallback = document.createElement("div");
      fallback.className = "avatar-fallback";
      fallback.textContent = profile.name.charAt(0).toUpperCase();
      img.replaceWith(fallback);
    };

    const title = document.createElement("h5");
    title.className = "card-title mt-3";
    title.textContent = profile.name;

    const bio = document.createElement("p");
    bio.className = "card-text bio";
    bio.textContent = profile.bio;

    body.appendChild(img);
    body.appendChild(title);
    body.appendChild(bio);
    card.appendChild(banner);
    card.appendChild(body);
    cardArea.appendChild(card);

    lastProfile = profile;
    cardActions.classList.remove("d-none");
  }

  /* ---------- copy JSON ---------- */
  const copyBtn = document.getElementById("copy-json");
  copyBtn.addEventListener("click", async function () {
    if (!lastProfile) { return; }
    const text = JSON.stringify(lastProfile, null, 2);
    try {
      await navigator.clipboard.writeText(text);
      copyBtn.textContent = "Copied!";
    } catch (e) {
      copyBtn.textContent = "Copy failed";
    }
    setTimeout(function () { copyBtn.textContent = "Copy JSON"; }, 1500);
  });

  /* ---------- recent cards (click one to refill the form) ---------- */
  function renderRecent() {
    const items = load(RECENT_KEY, []);
    recentList.innerHTML = "";
    recentPanel.classList.toggle("d-none", items.length === 0);
    items.forEach(function (p) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "list-group-item list-group-item-action recent-item";
      btn.textContent = p.name;
      btn.addEventListener("click", function () {
        document.getElementById("name").value = p.name;
        bioEl.value = p.bio;
        document.getElementById("image_url").value = p.image_url;
        document.getElementById("theme").value = p.theme;
        bioCount.textContent = p.bio.length;
        clearErrors();
      });
      recentList.appendChild(btn);
    });
  }

  function addRecent(profile) {
    const items = load(RECENT_KEY, []).filter(function (p) {
      return !(p.name === profile.name && p.image_url === profile.image_url);
    });
    items.unshift(profile);
    save(RECENT_KEY, items.slice(0, MAX_RECENT));
    renderRecent();
  }

  document.getElementById("clear-recent").addEventListener("click", function () {
    save(RECENT_KEY, []);
    renderRecent();
  });
  renderRecent();

  /* ---------- submit ---------- */
  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    clearErrors();

    const payload = {
      name: document.getElementById("name").value,
      bio: bioEl.value,
      image_url: document.getElementById("image_url").value,
      theme: document.getElementById("theme").value
    };

    button.disabled = true;
    button.textContent = "Generating...";
    try {
      const res = await fetch("/profile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json().catch(function () { return {}; });
      if (!res.ok) {
        cardArea.innerHTML = "";
        cardActions.classList.add("d-none");
        lastProfile = null;
        showError(data.error || "Something went wrong.", data.field);
        return;
      }
      buildCard(data);
      addRecent(data);
    } catch (e) {
      showError("Could not reach the server.");
    } finally {
      button.disabled = false;
      button.textContent = "Generate Card";
    }
  });
})();

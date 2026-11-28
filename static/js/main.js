/**
 * ExcuseIQ — Frontend Client Architecture & Interactions
 */

// Global State
let currentVariations = [];
let selectedLength = "Medium";
let selectedStrength = "Balanced";
let activeTransformCardIndex = null;
let activeLangCardIndex = null;
let currentTransformTone = "Professional";
let currentTargetLang = "English";

// Utilities
const $ = (id) => document.getElementById(id);

function showToast(message, type = "info") {
  const container = $("toastContainer");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  
  let iconClass = "fa-circle-info";
  if (type === "success") iconClass = "fa-circle-check";
  if (type === "error") iconClass = "fa-triangle-exclamation";

  toast.innerHTML = `<i class="fa-solid ${iconClass}"></i> <span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateX(30px)";
    setTimeout(() => toast.remove(), 250);
  }, 2800);
}

// ================= INITIALIZATION =================
document.addEventListener("DOMContentLoaded", () => {
  // Studio Textarea Counter
  const contextInput = $("contextInput");
  if (contextInput) {
    contextInput.addEventListener("input", () => {
      const len = contextInput.value.length;
      const countEl = $("charCount");
      if (countEl) countEl.textContent = `${len} / 2000`;
    });

    // Keyboard shortcut: Ctrl + Enter / Cmd + Enter
    contextInput.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        const genBtn = $("generateMainBtn");
        if (genBtn) genBtn.click();
      }
    });
  }

  // Clear context button
  const clearBtn = $("clearContextBtn");
  if (clearBtn && contextInput) {
    clearBtn.addEventListener("click", () => {
      contextInput.value = "";
      const countEl = $("charCount");
      if (countEl) countEl.textContent = "0 / 2000";
      contextInput.focus();
    });
  }

  // Length Segment Buttons
  document.querySelectorAll("#lengthSelector .segment-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#lengthSelector .segment-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      selectedLength = btn.dataset.val;
    });
  });

  // Strength Selector Pills
  document.querySelectorAll(".strength-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      document.querySelectorAll(".strength-pill").forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      selectedStrength = pill.dataset.strength;
      const label = $("strengthLabel");
      if (label) {
        label.textContent = `${selectedStrength} Depth`;
        label.className = `strength-badge badge-${selectedStrength.toLowerCase()}`;
      }
    });
  });

  // Situation Select Change -> Update Suggestions
  const sitSelect = $("situationSelect");
  if (sitSelect) {
    sitSelect.addEventListener("change", () => {
      fetchSuggestions(sitSelect.value);
    });
  }

  // Main Generate Button
  const genBtn = $("generateMainBtn");
  if (genBtn) {
    genBtn.addEventListener("click", handleMainGenerate);
  }

  // Re-roll All Button
  const reAllBtn = $("regenerateAllBtn");
  if (reAllBtn) {
    reAllBtn.addEventListener("click", handleMainGenerate);
  }

  // Logout Button in navbar
  const logoutBtn = $("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", async () => {
      try {
        await fetch("/api/auth/logout", { method: "POST" });
        showToast("Logged out successfully.", "info");
        setTimeout(() => location.reload(), 500);
      } catch (err) {
        location.href = "/";
      }
    });
  }

  // Privacy Mode Button in Studio Header
  const privBtn = $("privacyModeBtn");
  if (privBtn) {
    privBtn.addEventListener("click", confirmClearHistory);
  }

  // Hero Quick Preview Generator
  const quickGenBtn = $("quickGenerateBtn");
  if (quickGenBtn) {
    quickGenBtn.addEventListener("click", handleQuickGenerate);
  }

  // Tone Modal Chips
  document.querySelectorAll(".tone-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".tone-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      currentTransformTone = chip.dataset.tone;
    });
  });

  // Tone Transform Apply Button
  const applyToneBtn = $("applyToneTransformBtn");
  if (applyToneBtn) {
    applyToneBtn.addEventListener("click", applyToneTransformation);
  }

  // Language Modal Chips
  document.querySelectorAll(".lang-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".lang-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      currentTargetLang = chip.dataset.lang;
    });
  });

  // Language Convert Apply Button
  const applyLangBtn = $("applyLangConvertBtn");
  if (applyLangBtn) {
    applyLangBtn.addEventListener("click", applyLanguageConversion);
  }
});

// ================= SUGGESTIONS =================
async function fetchSuggestions(situation) {
  const container = $("smartSuggestionsContainer");
  if (!container) return;

  try {
    const res = await fetch(`/api/suggestions/${encodeURIComponent(situation)}`);
    const data = await res.json();
    if (data.ok && data.suggestions) {
      container.innerHTML = "";
      data.suggestions.forEach((item) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "suggestion-chip";
        btn.textContent = item;
        btn.onclick = () => applySuggestion(item);
        container.appendChild(btn);
      });
    }
  } catch (e) {
    console.error("Failed to fetch suggestions:", e);
  }
}

function applySuggestion(text) {
  const contextInput = $("contextInput");
  if (!contextInput) return;
  contextInput.value = text;
  contextInput.focus();
  const countEl = $("charCount");
  if (countEl) countEl.textContent = `${text.length} / 2000`;
  showToast("Suggestion applied to context!", "success");
}

// ================= MAIN GENERATOR LOGIC =================
async function handleMainGenerate() {
  const contextInput = $("contextInput");
  const situationSelect = $("situationSelect");
  const toneSelect = $("toneSelect");
  const languageSelect = $("languageSelect");
  const formatSelect = $("formatSelect");
  const genBtn = $("generateMainBtn");

  const context = (contextInput ? contextInput.value : "").trim();
  if (context.length < 3) {
    showToast("Please describe your situation in a little more detail (at least 3 characters).", "error");
    if (contextInput) contextInput.focus();
    return;
  }

  const payload = {
    situation: situationSelect ? situationSelect.value : "Other",
    context: context,
    tone: toneSelect ? toneSelect.value : "Polite",
    language: languageSelect ? languageSelect.value : "English",
    length: selectedLength,
    format_type: formatSelect ? formatSelect.value : "WhatsApp Message",
    strength: selectedStrength
  };

  // UI state -> Loading
  if (genBtn) {
    genBtn.disabled = true;
    genBtn.innerHTML = `
      <div class="btn-generate-content">
        <i class="fa-solid fa-spinner fa-spin"></i>
        <span>CRAFTING 3 VARIATIONS...</span>
      </div>
    `;
  }

  const emptyEl = $("resultsEmpty");
  const loadingEl = $("resultsLoading");
  const containerEl = $("resultsContainer");
  const statusEl = $("resultsStatus");
  const reAllBtn = $("regenerateAllBtn");

  if (emptyEl) emptyEl.style.display = "none";
  if (containerEl) containerEl.style.display = "none";
  if (loadingEl) loadingEl.style.display = "flex";
  if (statusEl) statusEl.textContent = "Synthesizing options...";

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (!res.ok || !data.ok) {
      throw new Error(data.error || "Generation failed. Please try again.");
    }

    currentVariations = data.variations || [];

    // Render variations
    renderVariations(currentVariations, payload);

    if (loadingEl) loadingEl.style.display = "none";
    if (containerEl) containerEl.style.display = "flex";
    if (reAllBtn) reAllBtn.style.display = "inline-flex";

    // Update status badge
    if (statusEl) {
      statusEl.textContent = `${data.variations.length} Options Ready (${data.engine_used})`;
    }

    const engineBadge = $("engineStatusBadge");
    if (engineBadge && data.engine_used) {
      engineBadge.innerHTML = `<i class="fa-solid fa-microchip"></i> <span>${data.engine_used}</span>`;
    }

    showToast("3 tailored variations crafted successfully!", "success");

  } catch (err) {
    if (loadingEl) loadingEl.style.display = "none";
    if (emptyEl) emptyEl.style.display = "flex";
    if (statusEl) statusEl.textContent = "Generation Failed";
    showToast(err.message, "error");
  } finally {
    if (genBtn) {
      genBtn.disabled = false;
      genBtn.innerHTML = `
        <div class="btn-generate-content">
          <i class="fa-solid fa-wand-magic-sparkles"></i>
          <span>GENERATE SMART EXCUSE</span>
          <i class="fa-solid fa-arrow-right"></i>
        </div>
        <span class="kbd-hint">Ctrl + Enter</span>
      `;
    }
  }
}

function renderVariations(variations, meta) {
  variations.forEach((item, idx) => {
    const textEl = $(`cardText-${idx}`);
    const toneTag = $(`cardTone-${idx}`);

    if (toneTag) toneTag.textContent = `${meta.tone} • ${meta.language}`;

    if (textEl) {
      // Typewriter animation effect
      typewriterEffect(textEl, item.text);
    }
  });
}

function typewriterEffect(element, fullText) {
  element.textContent = "";
  let i = 0;
  const speed = 12; // ms per chunk
  const step = 3;   // chars at once for smooth speed

  function type() {
    if (i < fullText.length) {
      element.textContent += fullText.slice(i, i + step);
      i += step;
      setTimeout(type, speed);
    } else {
      element.textContent = fullText;
    }
  }
  type();
}

// ================= CARD ACTIONS =================

async function copyCardResponse(index) {
  const textEl = $(`cardText-${index}`);
  if (!textEl) return;
  const text = textEl.textContent.trim();
  if (!text) return;

  try {
    await navigator.clipboard.writeText(text);
    showToast("Copied response to clipboard!", "success");
  } catch (e) {
    // Fallback copy
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
    showToast("Copied to clipboard!", "success");
  }
}

async function regenerateSingle(index) {
  const textEl = $(`cardText-${index}`);
  if (!textEl) return;

  showToast(`Regenerating option #${index + 1}...`, "info");
  textEl.innerHTML = `<span class="text-muted"><i class="fa-solid fa-spinner fa-spin"></i> Refining variation...</span>`;

  // Slightly vary the context/tone or call API
  const contextInput = $("contextInput");
  const situationSelect = $("situationSelect");
  const toneSelect = $("toneSelect");
  const languageSelect = $("languageSelect");
  const formatSelect = $("formatSelect");

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        situation: situationSelect ? situationSelect.value : "Other",
        context: contextInput ? contextInput.value : "",
        tone: toneSelect ? toneSelect.value : "Polite",
        language: languageSelect ? languageSelect.value : "English",
        length: selectedLength,
        format_type: formatSelect ? formatSelect.value : "WhatsApp Message",
        strength: selectedStrength
      })
    });
    const data = await res.json();
    if (data.ok && data.variations && data.variations[index]) {
      currentVariations[index] = data.variations[index];
      typewriterEffect(textEl, data.variations[index].text);
      showToast(`Variation #${index + 1} updated!`, "success");
    }
  } catch (e) {
    showToast("Could not regenerate variation.", "error");
  }
}

async function saveCardFavorite(index) {
  const textEl = $(`cardText-${index}`);
  if (!textEl) return;
  const text = textEl.textContent.trim();
  if (!text) return;

  const sitSelect = $("situationSelect");
  const toneSelect = $("toneSelect");
  const langSelect = $("languageSelect");
  const formatSelect = $("formatSelect");

  const labels = ["Simple & Natural", "Professional & Polite", "Creative & Friendly"];

  try {
    const res = await fetch("/api/favorites", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        response_text: text,
        situation: sitSelect ? sitSelect.value : "General",
        variation_label: labels[index] || "Generated Excuse",
        tone: toneSelect ? toneSelect.value : "Polite",
        language: langSelect ? langSelect.value : "English",
        format_type: formatSelect ? formatSelect.value : "WhatsApp Message"
      })
    });
    const data = await res.json();
    if (data.ok) {
      showToast(data.message || "Saved to favorites!", "success");
      // Add visual active state to button
      const card = $(`card-${index}`);
      if (card) {
        const favBtn = card.querySelector(".fav-btn");
        if (favBtn) favBtn.classList.add("favorited");
      }
    } else {
      showToast(data.error || "Could not save favorite.", "error");
    }
  } catch (e) {
    showToast("Error saving to favorites.", "error");
  }
}

function downloadCardText(index) {
  const textEl = $(`cardText-${index}`);
  if (!textEl) return;
  const text = textEl.textContent.trim();
  const situation = $("situationSelect") ? $("situationSelect").value : "ExcuseIQ";
  const tone = $("toneSelect") ? $("toneSelect").value : "Polite";

  const url = `/download?text=${encodeURIComponent(text)}&situation=${encodeURIComponent(situation)}&tone=${encodeURIComponent(tone)}`;
  const a = document.createElement("a");
  a.href = url;
  a.download = `ExcuseIQ_${situation.replace(/\s+/g, "_")}.txt`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  showToast("Downloaded explanation as TXT file.", "info");
}

async function shareCardText(index) {
  const textEl = $(`cardText-${index}`);
  if (!textEl) return;
  const text = textEl.textContent.trim();

  if (navigator.share) {
    try {
      await navigator.share({
        title: "ExcuseIQ Explanation",
        text: text
      });
      showToast("Shared successfully!", "success");
    } catch (e) {
      // User cancelled share
    }
  } else {
    await navigator.clipboard.writeText(text);
    showToast("Share link/text copied to clipboard!", "success");
  }
}

// ================= TONE TRANSFORMER MODAL =================
function transformCardTone(index) {
  activeTransformCardIndex = index;
  const textEl = $(`cardText-${index}`);
  const previewEl = $("toneOriginalText");
  const modal = $("toneModal");

  if (textEl && previewEl) {
    previewEl.textContent = textEl.textContent.trim();
  }
  if (modal) modal.classList.add("show");
}

function closeToneModal() {
  const modal = $("toneModal");
  if (modal) modal.classList.remove("show");
}

async function applyToneTransformation() {
  if (activeTransformCardIndex === null) return;
  const textEl = $(`cardText-${activeTransformCardIndex}`);
  if (!textEl) return;
  const currentText = textEl.textContent.trim();

  const btn = $("applyToneTransformBtn");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Transforming...`;
  }

  try {
    const res = await fetch("/api/transform", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: currentText,
        tone: currentTransformTone
      })
    });
    const data = await res.json();
    if (data.ok && data.transformed_text) {
      typewriterEffect(textEl, data.transformed_text);
      const toneTag = $(`cardTone-${activeTransformCardIndex}`);
      if (toneTag) toneTag.textContent = `${data.tone} (Transformed)`;
      showToast(`Tone transformed to ${data.tone}!`, "success");
      closeToneModal();
    } else {
      showToast(data.error || "Tone transformation failed.", "error");
    }
  } catch (e) {
    showToast("Error transforming tone.", "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `Transform Tone <i class="fa-solid fa-sparkles"></i>`;
    }
  }
}

// ================= LANGUAGE SWITCHER MODAL =================
function switchCardLang(index) {
  activeLangCardIndex = index;
  const textEl = $(`cardText-${index}`);
  const previewEl = $("langOriginalText");
  const modal = $("langModal");

  if (textEl && previewEl) {
    previewEl.textContent = textEl.textContent.trim();
  }
  if (modal) modal.classList.add("show");
}

function closeLangModal() {
  const modal = $("langModal");
  if (modal) modal.classList.remove("show");
}

async function applyLanguageConversion() {
  if (activeLangCardIndex === null) return;
  const textEl = $(`cardText-${activeLangCardIndex}`);
  if (!textEl) return;
  const currentText = textEl.textContent.trim();

  const btn = $("applyLangConvertBtn");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Converting...`;
  }

  try {
    const res = await fetch("/api/translate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: currentText,
        target_language: currentTargetLang
      })
    });
    const data = await res.json();
    if (data.ok && data.translated_text) {
      typewriterEffect(textEl, data.translated_text);
      const toneTag = $(`cardTone-${activeLangCardIndex}`);
      if (toneTag) toneTag.textContent = `${toneTag.textContent.split("•")[0]} • ${data.target_language}`;
      showToast(`Converted to ${data.target_language}!`, "success");
      closeLangModal();
    } else {
      showToast(data.error || "Translation failed.", "error");
    }
  } catch (e) {
    showToast("Error converting language.", "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `Convert Language <i class="fa-solid fa-arrow-right"></i>`;
    }
  }
}

// ================= PRIVACY MODE (CLEAR HISTORY) =================
async function confirmClearHistory() {
  const confirmed = confirm("Privacy Mode: Are you sure you want to permanently clear all your generation history? This action cannot be undone.");
  if (!confirmed) return;

  try {
    const res = await fetch("/api/history/clear", { method: "POST" });
    const data = await res.json();
    if (data.ok) {
      showToast("Privacy Mode: All generation records deleted.", "success");
      // If currently on history page, reload list
      if ($("historyListContainer")) {
        loadHistoryData();
      }
    } else {
      showToast(data.error || "Failed to clear history.", "error");
    }
  } catch (e) {
    showToast("Error clearing history.", "error");
  }
}

// ================= HERO QUICK PREVIEW =================
async function handleQuickGenerate() {
  const situation = $("quickSituation") ? $("quickSituation").value : "Late Arrival";
  const tone = $("quickTone") ? $("quickTone").value : "Polite";
  const lang = $("quickLang") ? $("quickLang").value : "English";
  const context = $("quickContext") ? $("quickContext").value.trim() : "";
  const resultText = $("quickResultText");

  if (!context) {
    showToast("Please provide quick context.", "error");
    return;
  }

  if (resultText) {
    resultText.innerHTML = `<span class="text-muted"><i class="fa-solid fa-spinner fa-spin"></i> Generating preview...</span>`;
  }

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        situation,
        context,
        tone,
        language: lang,
        length: "Short",
        format_type: "Short Text Message",
        strength: "Simple"
      })
    });
    const data = await res.json();
    if (data.ok && data.variations && data.variations.length > 0) {
      if (resultText) typewriterEffect(resultText, data.variations[0].text);
      showToast("Quick preview updated!", "success");
    }
  } catch (e) {
    if (resultText) resultText.textContent = "Could not generate quick preview.";
  }
}

function copyQuickText() {
  const textEl = $("quickResultText");
  if (!textEl) return;
  navigator.clipboard.writeText(textEl.textContent.trim());
  showToast("Quick sample copied!", "success");
}

// ================= AUTH FORM HANDLERS =================
async function handleLoginSubmit(e) {
  e.preventDefault();
  const email = $("loginEmail").value.trim();
  const password = $("loginPassword").value;
  const errorBox = $("authErrorMsg");
  const btn = $("loginSubmitBtn");

  if (errorBox) errorBox.style.display = "none";
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Signing in...`;
  }

  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (data.ok) {
      showToast("Signed in successfully! Redirecting...", "success");
      setTimeout(() => location.href = "/dashboard", 600);
    } else {
      if (errorBox) {
        errorBox.textContent = data.error || "Login failed.";
        errorBox.style.display = "block";
      }
    }
  } catch (err) {
    if (errorBox) {
      errorBox.textContent = "Network error. Please try again.";
      errorBox.style.display = "block";
    }
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<span>Sign In</span> <i class="fa-solid fa-arrow-right"></i>`;
    }
  }
}

async function handleRegisterSubmit(e) {
  e.preventDefault();
  const username = $("regUsername").value.trim();
  const email = $("regEmail").value.trim();
  const password = $("regPassword").value;
  const errorBox = $("authErrorMsg");
  const btn = $("regSubmitBtn");

  if (errorBox) errorBox.style.display = "none";
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Creating account...`;
  }

  try {
    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, email, password })
    });
    const data = await res.json();
    if (data.ok) {
      showToast("Account created! Redirecting to studio...", "success");
      setTimeout(() => location.href = "/dashboard", 600);
    } else {
      if (errorBox) {
        errorBox.textContent = data.error || "Registration failed.";
        errorBox.style.display = "block";
      }
    }
  } catch (err) {
    if (errorBox) {
      errorBox.textContent = "Network error. Please try again.";
      errorBox.style.display = "block";
    }
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<span>Create Account</span> <i class="fa-solid fa-sparkles"></i>`;
    }
  }
}

async function handleAdminLoginSubmit(e) {
  e.preventDefault();
  const username = $("adminUsername").value.trim();
  const password = $("adminPassword").value;
  const errorBox = $("adminAuthErrorMsg");
  const btn = $("adminLoginBtn");

  if (errorBox) errorBox.style.display = "none";
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Unlocking...`;
  }

  try {
    const res = await fetch("/admin/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });
    const data = await res.json();
    if (data.ok) {
      showToast("Admin access granted! Redirecting...", "success");
      setTimeout(() => location.reload(), 400);
    } else {
      if (errorBox) {
        errorBox.textContent = data.error || "Invalid admin credentials.";
        errorBox.style.display = "block";
      }
    }
  } catch (err) {
    if (errorBox) {
      errorBox.textContent = "Network error during authentication.";
      errorBox.style.display = "block";
    }
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<span>Unlock Portal</span> <i class="fa-solid fa-unlock"></i>`;
    }
  }
}

// ================= HISTORY DATA VIEWER =================
let allHistoryItems = [];

async function loadHistoryData() {
  const container = $("historyListContainer");
  if (!container) return;

  const sitFilter = $("historyFilterSituation") ? $("historyFilterSituation").value : "All";
  const toneFilter = $("historyFilterTone") ? $("historyFilterTone").value : "All";

  try {
    const res = await fetch(`/api/history?situation=${encodeURIComponent(sitFilter)}&tone=${encodeURIComponent(toneFilter)}`);
    const data = await res.json();

    if (!data.ok || !data.items || data.items.length === 0) {
      container.innerHTML = `
        <div class="results-empty-state">
          <div class="empty-icon-radar"><i class="fa-solid fa-clock-rotate-left"></i></div>
          <h3>No Generation History Found</h3>
          <p>Your generated explanations will appear here. Go to the Studio and craft your first excuse!</p>
          <a href="/dashboard" class="btn btn-primary btn-sm mt-3">Open Studio &rarr;</a>
        </div>
      `;
      return;
    }

    allHistoryItems = data.items;
    renderHistoryItems(allHistoryItems);

  } catch (e) {
    container.innerHTML = `<p class="text-danger py-4 text-center">Failed to load generation history.</p>`;
  }
}

function renderHistoryItems(items) {
  const container = $("historyListContainer");
  if (!container) return;
  container.innerHTML = "";

  items.forEach((item) => {
    const card = document.createElement("article");
    card.className = "history-card glass-panel";
    card.id = `hist-card-${item.id}`;

    let variationsHtml = "";
    if (item.responses && Array.isArray(item.responses)) {
      item.responses.forEach((v) => {
        variationsHtml += `
          <div class="history-var-col">
            <div class="history-var-head">
              <span>${v.label}</span>
              <button class="btn-copy-sm" onclick="copyRawText('${encodeURIComponent(v.text)}')"><i class="fa-regular fa-copy"></i> Copy</button>
            </div>
            <div class="history-var-text">${v.text}</div>
          </div>
        `;
      });
    }

    card.innerHTML = `
      <div class="history-card-header">
        <div class="history-badges">
          <span class="badge-tag"><i class="fa-solid fa-tag"></i> ${item.situation}</span>
          <span class="badge-tag"><i class="fa-solid fa-feather"></i> ${item.tone}</span>
          <span class="badge-tag"><i class="fa-solid fa-globe"></i> ${item.language}</span>
          <span class="badge-tag"><i class="fa-solid fa-paper-plane"></i> ${item.format_type}</span>
          <span class="badge-tag text-cyan"><i class="fa-solid fa-microchip"></i> ${item.engine_used || 'Offline Engine'}</span>
        </div>
        <div class="d-flex align-items-center gap-2">
          <small class="text-muted mr-3">${item.created_at}</small>
          <button class="btn-text-action text-danger" onclick="deleteHistoryItem(${item.id})" title="Delete record">
            <i class="fa-regular fa-trash-can"></i>
          </button>
        </div>
      </div>
      <div class="history-context-box">
        <strong>Context provided:</strong> "${item.context}"
      </div>
      <div class="history-variations-grid">
        ${variationsHtml}
      </div>
    `;

    container.appendChild(card);
  });
}

function filterHistoryList() {
  const query = $("historySearchInput").value.toLowerCase().trim();
  if (!query) {
    renderHistoryItems(allHistoryItems);
    return;
  }
  const filtered = allHistoryItems.filter((item) => {
    return (
      item.situation.toLowerCase().includes(query) ||
      item.context.toLowerCase().includes(query) ||
      item.tone.toLowerCase().includes(query) ||
      (item.responses && JSON.stringify(item.responses).toLowerCase().includes(query))
    );
  });
  renderHistoryItems(filtered);
}

async function deleteHistoryItem(id) {
  if (!confirm("Delete this history record?")) return;
  try {
    const res = await fetch(`/api/history/${id}`, { method: "DELETE" });
    const data = await res.json();
    if (data.ok) {
      const el = $(`hist-card-${id}`);
      if (el) el.remove();
      showToast("History item deleted.", "info");
    } else {
      showToast(data.error || "Could not delete.", "error");
    }
  } catch (e) {
    showToast("Error deleting item.", "error");
  }
}

function copyRawText(encoded) {
  const text = decodeURIComponent(encoded);
  navigator.clipboard.writeText(text);
  showToast("Copied to clipboard!", "success");
}

// ================= FAVORITES DATA VIEWER =================
let allFavoritesItems = [];

async function loadFavoritesData() {
  const container = $("favoritesListContainer");
  if (!container) return;

  try {
    const res = await fetch("/api/favorites");
    const data = await res.json();

    if (!data.ok || !data.favorites || data.favorites.length === 0) {
      container.innerHTML = `
        <div class="results-empty-state col-span-2" style="grid-column: 1 / -1;">
          <div class="empty-icon-radar"><i class="fa-regular fa-bookmark"></i></div>
          <h3>No Favorites Saved Yet</h3>
          <p>Click "Save to Favorites" on any crafted excuse card in the Studio to bookmark it here.</p>
          <a href="/dashboard" class="btn btn-primary btn-sm mt-3">Go to Studio &rarr;</a>
        </div>
      `;
      return;
    }

    allFavoritesItems = data.favorites;
    renderFavorites(allFavoritesItems);

  } catch (e) {
    container.innerHTML = `<p class="text-danger py-4 text-center">Failed to load favorites.</p>`;
  }
}

function renderFavorites(items) {
  const container = $("favoritesListContainer");
  if (!container) return;
  container.innerHTML = "";

  items.forEach((item) => {
    const card = document.createElement("article");
    card.className = "favorite-card glass-panel";
    card.id = `fav-card-${item.id}`;

    card.innerHTML = `
      <div class="favorite-header">
        <div class="history-badges">
          <span class="badge-tag">${item.situation}</span>
          ${item.tone ? `<span class="badge-tag">${item.tone}</span>` : ""}
          ${item.language ? `<span class="badge-tag">${item.language}</span>` : ""}
        </div>
        <button class="btn-text-action text-danger" onclick="deleteFavoriteItem(${item.id})" title="Remove from favorites">
          <i class="fa-solid fa-trash-can"></i>
        </button>
      </div>
      <div class="favorite-text">${item.response_text}</div>
      <div class="card-tools">
        <button class="card-action-btn copy-btn" onclick="copyRawText('${encodeURIComponent(item.response_text)}')">
          <i class="fa-regular fa-copy"></i> Copy
        </button>
        <button class="card-action-btn download-btn" onclick="downloadFavoriteText('${encodeURIComponent(item.response_text)}', '${encodeURIComponent(item.situation)}')">
          <i class="fa-solid fa-arrow-down-to-bracket"></i> Download TXT
        </button>
      </div>
    `;

    container.appendChild(card);
  });
}

function filterFavoritesList() {
  const query = $("favSearchInput").value.toLowerCase().trim();
  if (!query) {
    renderFavorites(allFavoritesItems);
    return;
  }
  const filtered = allFavoritesItems.filter((item) => {
    return (
      item.situation.toLowerCase().includes(query) ||
      item.response_text.toLowerCase().includes(query) ||
      (item.tone && item.tone.toLowerCase().includes(query))
    );
  });
  renderFavorites(filtered);
}

async function deleteFavoriteItem(id) {
  try {
    const res = await fetch(`/api/favorites/${id}`, { method: "DELETE" });
    const data = await res.json();
    if (data.ok) {
      const el = $(`fav-card-${id}`);
      if (el) el.remove();
      showToast("Removed from favorites.", "info");
    } else {
      showToast(data.error || "Could not remove.", "error");
    }
  } catch (e) {
    showToast("Error removing favorite.", "error");
  }
}

function downloadFavoriteText(encodedText, encodedSit) {
  const text = decodeURIComponent(encodedText);
  const sit = decodeURIComponent(encodedSit);
  const url = `/download?text=${encodeURIComponent(text)}&situation=${encodeURIComponent(sit)}`;
  const a = document.createElement("a");
  a.href = url;
  a.download = `ExcuseIQ_Fav_${sit.replace(/\s+/g, "_")}.txt`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

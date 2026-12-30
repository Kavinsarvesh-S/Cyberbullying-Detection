(function () {
  "use strict";

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
    );

  /* ------------------------------------------------ Theme Switcher */
  function toggleTheme() {
    const current = document.documentElement.getAttribute("data-theme") || "dark";
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try {
      localStorage.setItem("cbd-theme", next);
    } catch (e) {
      /* storage unavailable */
    }
  }

  const themeToggle = $("#theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", toggleTheme);
  }

  /* ------------------------------------------------ Copy cURL Snippet */
  const copyBtn = $("#copy-curl-btn");
  if (copyBtn) {
    copyBtn.addEventListener("click", async () => {
      const code = $("#curl-code")?.innerText || "";
      const copyText = $("#copy-text");
      try {
        await navigator.clipboard.writeText(code);
        if (copyText) copyText.textContent = "Copied!";
        setTimeout(() => {
          if (copyText) copyText.textContent = "Copy cURL";
        }, 2000);
      } catch (err) {
        /* fallback */
      }
    });
  }

  /* ------------------------------------------------ Category Formatter */
  const formatCategory = (s) => {
    if (!s || s === "none" || s === "0" || s === "not_cyberbullying" || s === "neither") return "No Cyberbullying";
    if (s === "1") return "Cyberbullying";
    const names = {
      gender_sexism: "Sexism / Gender",
      gender: "Sexism / Gender",
      sexism: "Sexism",
      racism_ethnicity: "Racism / Ethnicity",
      ethnicity_racism: "Racism / Ethnicity",
      ethnicity: "Racism / Ethnicity",
      racism: "Racism",
      religion: "Religious Bullying",
      age: "Age-Based Bullying",
      offensive_language: "Offensive Language",
      hate_speech: "Hate Speech",
      other_cyberbullying: "Other Cyberbullying"
    };
    if (names[s]) return names[s];
    return String(s)
      .replace(/_/g, " ")
      .replace(/\b\w/g, (c) => c.toUpperCase());
  };
  const cap = (s) => formatCategory(String(s));

  async function postJSON(url, body) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const data = await res.json().catch(() => ({ error: "Unexpected response from classification service." }));
    if (!res.ok) throw new Error(data.error || "Analysis request failed.");
    return data;
  }

  /* ------------------------------------------------ Single Message Analysis */
  const form = $("#analyse-form");
  if (form) {
    const text = $("#text"),
      result = $("#result"),
      go = $("#go"),
      count = $("#count"),
      telemetryStatus = $("#telemetry-status");
    const HKEY = "cbd-history";

    const loadHist = () => {
      try {
        return JSON.parse(localStorage.getItem(HKEY)) || [];
      } catch (e) {
        return [];
      }
    };

    const saveHist = (h) => {
      try {
        localStorage.setItem(HKEY, JSON.stringify(h));
      } catch (e) {
        /* storage unavailable */
      }
    };

    function renderHistory() {
      const h = loadHist(),
        wrap = $("#history-wrap"),
        list = $("#history");
      wrap.hidden = h.length === 0;
      list.innerHTML = h
        .map(
          (e, i) => `<li><button type="button" class="history-item" data-i="${i}" title="${esc(e.text)}">
        <span class="history-text">${esc(e.text)}</span>
        <span class="badge ${e.flagged ? "badge-flag" : "badge-clear"}">${e.flagged ? esc(cap(e.category)) : "Clean"}</span></button></li>`
        )
        .join("");
    }

    function renderResult(d) {
      const flagged = d.flagged;
      result.dataset.state = flagged ? "flag" : "clear";
      if (telemetryStatus) {
        telemetryStatus.textContent = flagged ? "Flagged" : "Clean";
        telemetryStatus.className = "status-meta " + (flagged ? "meta-flagged" : "meta-clean");
      }

      const marked = d.segments
        .map((s) => (s.w > 0.05 ? `<mark style="--w:${s.w}" title="Attribution: ${(s.w * 100).toFixed(0)}%">${esc(s.t)}</mark>` : esc(s.t)))
        .join("");

      const order = Object.keys(d.scores).sort((a, b) => d.scores[b] - d.scores[a]);
      const win = flagged ? d.category : "not_cyberbullying";
      const metricRows = order
        .map(
          (k) => `<div class="distribution-row ${k === win ? "win" : ""}">
          <span class="dist-name">${formatCategory(k)}</span>
          <div class="dist-track"><div class="dist-fill" style="width:${d.scores[k]}%"></div></div>
          <span class="dist-val">${d.scores[k]}%</span>
        </div>`
        )
        .join("");

      const terms = d.key_terms.length
        ? `<div class="key-terms-line"><span class="key-terms-label">Influential words:</span> <span class="key-terms-list">${d.key_terms.map(esc).join(", ")}</span></div>`
        : "";

      result.innerHTML = `
        <div class="verdict-banner ${flagged ? "banner-flag" : "banner-clear"}">
          <div class="verdict-topline">
            <span class="badge ${flagged ? "badge-flag" : "badge-clear"}">
              ${flagged ? "Flagged as Cyberbullying" : "Clean — No Cyberbullying Detected"}
            </span>
            <span class="confidence-pill">Confidence: <strong>${d.confidence}%</strong></span>
          </div>
          <h3 class="verdict-title">${flagged ? esc(formatCategory(d.category)) : "Standard Non-Harassing Content"}</h3>
          <p class="verdict-description">${
            flagged
              ? "Stage 1 detected cyberbullying (" + (d.stage1_confidence ?? d.confidence) + "% confidence), Checkpoint 2 cleared it as bullying, and Stage 2 classified it as " + esc(formatCategory(d.category)) + " (" + (d.stage2_confidence ?? d.confidence) + "% subtype confidence)."
              : d.rescued_by_checkpoint
              ? "Stage 1 flagged this message (" + d.stage1_confidence + "%), but Checkpoint 2 re-verified it as Clean (" + d.checkpoint_clean_confidence + "% clean confidence, threshold ≥ 60%)."
              : "Stage 1 cleared this message as non-cyberbullying (" + (d.stage1_confidence ?? d.confidence) + "% confidence). Stage 2 was skipped."
          }</p>
        </div>

        <div class="influence-section">
          <div class="section-subhead">
            <h4>Word Influence & Attribution</h4>
            <span class="subhead-meta">Higher highlight intensity = stronger influence</span>
          </div>
          <div class="marked-text-box">${marked}</div>
          ${terms}
        </div>

        <div class="distribution-section">
          <div class="section-subhead">
            <h4>Confidence Across Categories</h4>
          </div>
          <div class="distribution-bars" id="bars-chart-wrap">
            ${metricRows}
          </div>
        </div>

        <details class="details-drawer">
          <summary>View preprocessed tokens</summary>
          <div class="drawer-content">
            <code>${esc(d.cleaned || "(empty after filtering)")}</code>
          </div>
        </details>

        <div class="calibration-note">
          Stage 1 (Calibrated LinearSVC) gates Clean vs. Bullying; Checkpoint 2 (6-class LogisticRegression, ≥ 60% clean) rescues false alarms; Stage 2 (5-class LogisticRegression) scores bullying subtypes without dilution.
        </div>`;

    }

    function renderError(msg) {
      result.dataset.state = "empty";
      if (telemetryStatus) {
        telemetryStatus.textContent = "Error";
        telemetryStatus.className = "status-meta meta-error";
      }
      result.innerHTML = `<div class="alert alert-error" role="alert">${esc(msg)}</div>`;
    }

    async function run() {
      const value = text.value.trim();
      if (!value) {
        renderError("Please enter some text to analyze.");
        text.focus();
        return;
      }
      go.disabled = true;
      go.innerHTML = `<span>Analyzing...</span>`;
      try {
        const d = await postJSON("/api/analyze", { text: value });
        renderResult(d);
        const h = loadHist().filter((e) => e.text !== value);
        h.unshift({ text: value, flagged: d.flagged, category: d.category });
        saveHist(h.slice(0, 8));
        renderHistory();
      } catch (err) {
        renderError(err.message);
      } finally {
        go.disabled = false;
        go.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="5 3 19 12 5 21 5 3"/></svg><span>Analyze message</span>`;
      }
    }

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      run();
    });

    text.addEventListener("input", () => {
      count.textContent = `${text.value.length} / 2,000 characters`;
    });

    text.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        run();
      }
    });

    $("#clear").addEventListener("click", () => {
      text.value = "";
      count.textContent = "0 / 2,000 characters";
      result.dataset.state = "empty";
      if (telemetryStatus) {
        telemetryStatus.textContent = "Awaiting input";
        telemetryStatus.className = "status-meta";
      }
      result.innerHTML = `
        <div class="empty-placeholder">
          <div class="empty-icon-box">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
              <polyline points="10 9 9 9 8 9"/>
            </svg>
          </div>
          <h3 class="empty-headline">No message analyzed yet</h3>
          <p class="empty-text">Enter text on the left and select <strong>Analyze message</strong>, or click any sample to view classification and word&nbsp;influence.</p>
        </div>`;
      text.focus();
    });

    const examples = $("#examples");
    if (examples) {
      examples.addEventListener("click", (e) => {
        const b = e.target.closest(".chip, .fix-btn");
        if (!b) return;
        text.value = b.dataset.text;
        count.textContent = `${text.value.length} / 2,000 characters`;
        run();
      });
    }

    const histList = $("#history");
    if (histList) {
      histList.addEventListener("click", (e) => {
        const b = e.target.closest("button");
        if (!b) return;
        const item = loadHist()[+b.dataset.i];
        if (item) {
          text.value = item.text;
          count.textContent = `${text.value.length} / 2,000 characters`;
          run();
        }
      });
    }

    const clearHist = $("#clear-history");
    if (clearHist) {
      clearHist.addEventListener("click", () => {
        saveHist([]);
        renderHistory();
      });
    }

    renderHistory();
  }

  /* ------------------------------------------------ Batch CSV Processing */
  const bform = $("#batch-form");
  if (bform) {
    const file = $("#file"),
      drop = $("#drop"),
      label = $("#drop-label"),
      err = $("#batch-error");
    const out = $("#batch-result"),
      body = $("#rows"),
      go = $("#batch-go");
    let rows = [],
      filter = "all";

    const showError = (m) => {
      err.textContent = m || "";
      err.hidden = !m;
    };

    file.addEventListener("change", () => {
      label.textContent = file.files[0] ? file.files[0].name : "Drop your CSV file here, or click to browse";
    });

    ["dragover", "dragenter"].forEach((ev) =>
      drop.addEventListener(ev, (e) => {
        e.preventDefault();
        drop.classList.add("over");
      })
    );

    ["dragleave", "drop"].forEach((ev) =>
      drop.addEventListener(ev, (e) => {
        e.preventDefault();
        drop.classList.remove("over");
      })
    );

    drop.addEventListener("drop", (e) => {
      if (e.dataTransfer.files.length) {
        file.files = e.dataTransfer.files;
        file.dispatchEvent(new Event("change"));
      }
    });

    function drawRows() {
      const list = filter === "flagged" ? rows.filter((r) => r.category) : rows;
      body.innerHTML = list.length
        ? list
            .map(
              (r) => `<tr>
                <td class="num">#${r.row}</td>
                <td class="msg">${esc(r.text)}</td>
                <td><span class="badge ${r.category ? "badge-flag" : "badge-clear"}">${
                r.category ? esc(formatCategory(r.category)) : "Clean"
              }</span></td>
                <td class="num">${r.confidence}%</td>
              </tr>`
            )
            .join("")
        : '<tr><td colspan="4" class="table-empty">No messages match the active filter.</td></tr>';
    }

    bform.addEventListener("submit", async (e) => {
      e.preventDefault();
      showError("");
      if (!file.files[0]) {
        showError("Please select a CSV file first.");
        return;
      }
      const fd = new FormData();
      fd.append("file", file.files[0]);
      go.disabled = true;
      go.innerHTML = `<span>Analyzing file...</span>`;
      try {
        const res = await fetch("/api/batch", { method: "POST", body: fd });
        const d = await res.json().catch(() => ({ error: "Failed to parse batch dataset." }));
        if (!res.ok) throw new Error(d.error || "Batch analysis failed.");

        rows = d.rows;
        filter = "all";
        $$(".seg-btn, .seg-eng-btn").forEach((b) =>
          b.setAttribute("aria-pressed", String(b.dataset.filter === "all"))
        );
        const pct = Math.round((d.flagged / d.total) * 100);
        const extra = Object.entries(d.counts)
          .filter(([k]) => k !== "none" && k !== "not_cyberbullying")
          .map(
            ([k, v]) => `<div class="metric-card"><b>${v}</b><span>${esc(cap(k))}</span></div>`
          )
          .join("");

        $("#stats").innerHTML = `
          <div class="metric-card"><b>${d.total}</b><span>Total messages${d.truncated ? " (limit reached)" : ""}</span></div>
          <div class="metric-card"><b class="color-flag">${d.flagged}</b><span>Flagged messages (${pct}%)</span></div>
          <div class="metric-card"><b class="color-clear">${d.total - d.flagged}</b><span>Clean messages (${100 - pct}%)</span></div>
          ${extra}`;

        drawRows();
        out.hidden = false;
        out.scrollIntoView({ behavior: "smooth", block: "start" });
      } catch (ex) {
        showError(ex.message);
        out.hidden = true;
      } finally {
        go.disabled = false;
        go.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="5 3 19 12 5 21 5 3"/></svg><span>Analyze file</span>`;
      }
    });

    $$(".seg-btn, .seg-eng-btn").forEach((b) =>
      b.addEventListener("click", () => {
        filter = b.dataset.filter;
        $$(".seg-btn, .seg-eng-btn").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        drawRows();
      })
    );

    const dlBtn = $("#download");
    if (dlBtn) {
      dlBtn.addEventListener("click", () => {
        const q = (v) => `"${String(v).replace(/"/g, '""')}"`;
        const csv = ["row,text,result,category,confidence"]
          .concat(rows.map((r) => [r.row, q(r.text), q(r.label), r.category, r.confidence].join(",")))
          .join("\n");
        const a = document.createElement("a");
        a.href = URL.createObjectURL(new Blob(["\ufeff" + csv], { type: "text/csv" }));
        a.download = "cyberbullying_analysis_results.csv";
        a.click();
        URL.revokeObjectURL(a.href);
      });
    }
  }

  /* ------------------------------------------------ Evaluation Curves Modal */
  const evalModal = $("#eval-modal");
  if (evalModal) {
    const modalImg = $("#modal-img");
    const modalTitle = $("#modal-title");
    const modalDesc = $("#modal-desc");
    const modalIcon = $("#modal-icon");
    const modalCloseBtn = $("#modal-close-btn");
    const modalDl = $("#modal-download-link");

    const modalData = {
      "modal-precision": {
        title: "Precision Curve (P_curve.png)",
        desc: "Precision metric across detection confidence thresholds for all classification classes.",
        img: "/static/images/precsion.png",
        iconClass: "icon-precision",
        iconSvg: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="3"/></svg>`
      },
      "modal-recall": {
        title: "Recall Curve (R_curve.png)",
        desc: "Recall metric evaluating proportion of actual target category instances correctly identified.",
        img: "/static/images/recall.png",
        iconClass: "icon-recall",
        iconSvg: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`
      },
      "modal-f1": {
        title: "F1-Confidence Curve (F1_curve.png)",
        desc: "Harmonic mean of Precision and Recall identifying optimal multi-class detection threshold.",
        img: "/static/images/f1-score.png",
        iconClass: "icon-f1",
        iconSvg: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="9" x2="20" y2="9"/><line x1="4" y1="15" x2="20" y2="15"/><line x1="10" y1="3" x2="8" y2="21"/><line x1="16" y1="3" x2="14" y2="21"/></svg>`
      },
      "modal-confusion": {
        title: "Confusion Matrix (confusion_matrix.png)",
        desc: "Class prediction confusion matrix illustrating true positives and cross-class classification.",
        img: "/static/images/confusion-matrix.png",
        iconClass: "icon-matrix",
        iconSvg: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="3" y1="15" x2="21" y2="15"/><line x1="9" y1="3" x2="9" y2="21"/><line x1="15" y1="3" x2="15" y2="21"/></svg>`
      }
    };

    function openModal(key) {
      const data = modalData[key];
      if (!data) return;
      modalTitle.textContent = data.title;
      modalDesc.textContent = data.desc;
      modalImg.src = data.img;
      modalImg.alt = data.title;
      modalDl.href = data.img;
      modalDl.download = data.img.split("/").pop();
      modalIcon.className = `eval-icon-badge ${data.iconClass}`;
      modalIcon.innerHTML = data.iconSvg;
      evalModal.classList.add("active");
      evalModal.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
    }

    function closeModal() {
      evalModal.classList.remove("active");
      evalModal.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
    }

    $$("[data-modal]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        openModal(trigger.dataset.modal);
      });
      trigger.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          openModal(trigger.dataset.modal);
        }
      });
    });

    if (modalCloseBtn) {
      modalCloseBtn.addEventListener("click", closeModal);
    }

    evalModal.addEventListener("click", (e) => {
      if (e.target === evalModal) {
        closeModal();
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && evalModal.classList.contains("active")) {
        closeModal();
      }
    });
  }

  /* ------------------------------------------------ Screenshot OCR Moderation */
  const ocrDropzone = $("#ocr-dropzone");
  if (ocrDropzone) {
    const fileInput = $("#ocr-file-input");
    const browseBtn = $("#browse-btn");
    const changeBtn = $("#change-image-btn");
    const previewStage = $("#image-preview-stage");
    const previewImg = $("#preview-img");
    const previewFilename = $("#preview-filename");
    const dropzoneContent = $("#dropzone-content");
    const runBtn = $("#ocr-run-btn");
    const clearBtn = $("#ocr-clear-btn");
    const alertBox = $("#ocr-status-alert");
    const textPanel = $("#extracted-text-panel");
    const textArea = $("#extracted-text-area");
    const tokenCount = $("#ocr-token-count");
    const reanalyzeBtn = $("#reanalyze-btn");

    const emptyState = $("#ocr-empty-state");
    const resultsContent = $("#ocr-results-content");
    const resultArea = $("#ocr-result-area");
    const verdictTime = $("#verdict-time");
    const verdictBanner = $("#ocr-verdict-banner");
    const verdictBadge = $("#ocr-verdict-badge");
    const verdictTitle = $("#ocr-verdict-title");
    const verdictDesc = $("#ocr-verdict-desc");
    const confidenceVal = $("#ocr-confidence-val");
    const markedBox = $("#ocr-marked-box");
    const distBars = $("#ocr-dist-bars");

    let currentFile = null;

    function showAlert(msg) {
      if (!alertBox) return;
      alertBox.textContent = msg;
      alertBox.hidden = false;
    }

    function hideAlert() {
      if (alertBox) alertBox.hidden = true;
    }

    function setFile(file) {
      if (!file) return;
      if (!file.type.startsWith("image/")) {
        showAlert("Please upload a valid image file (PNG, JPG, WEBP).");
        return;
      }
      if (file.size > 10 * 1024 * 1024) {
        showAlert("Image file exceeds the 10 MB maximum limit.");
        return;
      }

      currentFile = file;
      hideAlert();
      const reader = new FileReader();
      reader.onload = (e) => {
        previewImg.src = e.target.result;
        previewFilename.textContent = file.name;
        dropzoneContent.hidden = true;
        previewStage.hidden = false;
        runBtn.disabled = false;
        clearBtn.disabled = false;
      };
      reader.readAsDataURL(file);
    }

    function resetUI() {
      currentFile = null;
      if (fileInput) fileInput.value = "";
      dropzoneContent.hidden = false;
      previewStage.hidden = true;
      runBtn.disabled = true;
      clearBtn.disabled = true;
      textPanel.hidden = true;
      textArea.value = "";
      emptyState.hidden = false;
      resultsContent.hidden = true;
      if (resultArea) resultArea.setAttribute("data-state", "idle");
      if (verdictTime) verdictTime.textContent = "Ready";
      hideAlert();
    }

    if (changeBtn) {
      changeBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        fileInput.click();
      });
    }

    ocrDropzone.addEventListener("click", (e) => {
      if (e.target !== changeBtn && !currentFile) {
        fileInput.click();
      }
    });

    fileInput.addEventListener("change", (e) => {
      if (e.target.files && e.target.files[0]) {
        setFile(e.target.files[0]);
      }
    });

    ocrDropzone.addEventListener("dragover", (e) => {
      e.preventDefault();
      ocrDropzone.classList.add("over");
    });

    ocrDropzone.addEventListener("dragleave", () => {
      ocrDropzone.classList.remove("over");
    });

    ocrDropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      ocrDropzone.classList.remove("over");
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        setFile(e.dataTransfer.files[0]);
      }
    });

    // Paste screenshot directly from clipboard (Ctrl+V)
    window.addEventListener("paste", (e) => {
      const items = e.clipboardData?.items;
      if (!items) return;
      for (const item of items) {
        if (item.type.startsWith("image/")) {
          const file = item.getAsFile();
          if (file) {
            setFile(file);
            break;
          }
        }
      }
    });

    clearBtn.addEventListener("click", resetUI);

    function displayResults(data) {
      emptyState.hidden = true;
      resultsContent.hidden = false;

      const isFlagged = Boolean(data.flagged);
      if (resultArea) resultArea.setAttribute("data-state", isFlagged ? "flagged" : "clear");

      if (verdictBanner) {
        verdictBanner.className = `verdict-banner ${isFlagged ? "banner-flag" : "banner-clear"}`;
      }

      if (verdictBadge) {
        verdictBadge.className = `badge ${isFlagged ? "badge-flag" : "badge-clear"}`;
        verdictBadge.textContent = isFlagged ? "Cyberbullying Detected" : "No Cyberbullying Detected";
      }

      if (confidenceVal) {
        confidenceVal.textContent = `${data.confidence || 0}% confidence`;
      }

      if (verdictTitle) {
        verdictTitle.textContent = isFlagged
          ? `Flagged: ${data.category_display || formatCategory(data.category)}`
          : "Clean Content";
      }

      if (verdictDesc) {
        verdictDesc.textContent = isFlagged
          ? "Targeted lexical patterns indicative of online harassment were detected in this screenshot."
          : "No hostile linguistic patterns meeting harassment thresholds were found in this screenshot.";
      }

      if (verdictTime) {
        verdictTime.textContent = isFlagged ? "Threat Flagged" : "Clear";
        verdictTime.className = `status-meta ${isFlagged ? "meta-flagged" : "meta-clean"}`;
      }

      // Render token explainability
      if (markedBox) {
        if (data.segments && data.segments.length > 0) {
          markedBox.innerHTML = data.segments
            .map((s) => (s.w > 0 ? `<mark style="--w: ${s.w}">${esc(s.t)}</mark>` : esc(s.t)))
            .join("");
        } else {
          markedBox.textContent = data.extracted_text || textArea.value || "";
        }
      }

      // Render probability distribution bars
      if (distBars && data.scores) {
        distBars.innerHTML = Object.entries(data.scores)
          .sort((a, b) => b[1] - a[1])
          .map(([cls, pct]) => {
            const isWinner = (isFlagged && cls === data.category) || (!isFlagged && cls === "not_cyberbullying");
            return `
              <div class="distribution-row ${isWinner ? "win" : ""}">
                <span class="dist-name" title="${esc(formatCategory(cls))}">${esc(formatCategory(cls))}</span>
                <div class="dist-track">
                  <div class="dist-fill" style="width: ${pct}%"></div>
                </div>
                <span class="dist-val">${pct}%</span>
              </div>
            `;
          })
          .join("");
      }
    }

    // Run OCR + Analysis
    runBtn.addEventListener("click", async () => {
      if (!currentFile) return;
      hideAlert();
      runBtn.disabled = true;
      const originalBtnHtml = runBtn.innerHTML;
      runBtn.innerHTML = `
        <span class="spinner-inline" aria-hidden="true"></span>
        <span>Running OCR...</span>
      `;
      if (verdictTime) verdictTime.textContent = "Extracting text...";

      const formData = new FormData();
      formData.append("image", currentFile);

      try {
        const res = await fetch("/api/ocr-analyze", {
          method: "POST",
          body: formData
        });
        const data = await res.json();

        if (!res.ok) {
          if (data.extracted_text) {
            textPanel.hidden = false;
            textArea.value = data.extracted_text;
            tokenCount.textContent = `${data.extracted_text.length} characters`;
          }
          throw new Error(data.error || "Failed to process screenshot.");
        }

        // Show extracted text in editable textarea
        textPanel.hidden = false;
        textArea.value = data.extracted_text || "";
        tokenCount.textContent = `${(data.extracted_text || "").length} characters`;

        // Render classification verdict
        displayResults(data);
      } catch (err) {
        showAlert(err.message || "An error occurred during OCR evaluation.");
        if (verdictTime) verdictTime.textContent = "Error";
      } finally {
        runBtn.disabled = false;
        runBtn.innerHTML = originalBtnHtml;
      }
    });

    // Re-analyze edited text
    if (reanalyzeBtn) {
      reanalyzeBtn.addEventListener("click", async () => {
        const text = (textArea.value || "").trim();
        if (!text) {
          showAlert("Please enter or retain text to re-evaluate.");
          return;
        }
        reanalyzeBtn.disabled = true;
        reanalyzeBtn.textContent = "Analyzing...";

        try {
          const res = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
          });
          const data = await res.json();
          if (!res.ok) {
            throw new Error(data.error || "Failed to analyze text.");
          }
          displayResults(data);
          showAlert("Updated verdict based on edited text.", true);
        } catch (err) {
          showAlert(err.message || "Re-analysis failed.");
        } finally {
          reanalyzeBtn.disabled = false;
          reanalyzeBtn.innerHTML = `
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/>
            </svg>
            <span>Re-evaluate Text</span>
          `;
        }
      });
    }

    if (textArea) {
      textArea.addEventListener("input", () => {
        tokenCount.textContent = `${textArea.value.length} characters`;
      });
    }
  }
})();
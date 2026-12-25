/* CampusKit Offline-First Cross-Platform Web App */

const LOCAL_PROBLEMS_KEY = "campuskit_problems_v1";

const DEFAULT_PROBLEMS = [
  {
    id: "prob-101",
    title: "College portal rejects PDFs above 250 KB after scanning handwritten notes",
    category: "PDF & Docs",
    platform: "Web + Mobile + CLI",
    urgency: "High",
    description:
      "Every scholarship and assignment portal has strict KB limits, and online compressors add watermarks or upload private documents.",
    author: "CS-3rdYear",
    votes: 42,
    status: "Shipped",
  },
  {
    id: "prob-102",
    title: "External viva examiners grill random lines from our GitHub project code",
    category: "Labs & Viva",
    platform: "CLI + Skills",
    urgency: "High",
    description:
      "Need a tool that reads my actual project folder and asks tough architectural and edge-case questions before viva day.",
    author: "ECE-FinalYear",
    votes: 31,
    status: "Shipped",
  },
  {
    id: "prob-103",
    title: "Freshers fall for fake internships asking registration or training kit fees",
    category: "Placements & Scams",
    platform: "Web + CLI",
    urgency: "High",
    description:
      "Students need instant offline heuristics + community flags on job descriptions before paying money or signing unpaid bonds.",
    author: "TPO-Volunteer",
    votes: 27,
    status: "Shipped",
  },
  {
    id: "prob-104",
    title: "Hostel Wi-Fi 3GB daily cap breaks downloading large ML datasets repeatedly",
    category: "Hostel & Network",
    platform: "CLI (Win/Mac/Linux)",
    urgency: "Medium",
    description:
      "50 students in the same hostel download the same 6GB dataset individually. Need local-LAN peer caching with checksum verification.",
    author: "Hostel-B4",
    votes: 19,
    status: "Skill Planned",
  },
];

const SCAM_RULES = [
  {
    id: "fee_trap",
    severity: "HIGH",
    weight: 45,
    label: "Upfront Payment / Fee Language",
    patterns: [
      "registration fee",
      "training fee",
      "security deposit",
      "certificate fee",
      "pay for training",
      "kit charge",
      "enrollment fee",
      "refundable deposit",
    ],
    advice: "Legitimate internships pay you — never pay registration, certificate, or training kit fees.",
  },
  {
    id: "free_email",
    severity: "MEDIUM",
    weight: 20,
    label: "Free Consumer Email Domain for HR",
    patterns: ["@gmail.com", "@yahoo.com", "@outlook.com", "@hotmail.com", "@proton.me"],
    advice: "Verify official company domain email before sharing personal IDs.",
  },
  {
    id: "referral_pyramid",
    severity: "HIGH",
    weight: 35,
    label: "Referral / Mandatory Sales Quota Trap",
    patterns: ["bring 5 referrals", "refer friends", "sell courses", "commission only"],
    advice: "Watch out for commission-only MLM/course-selling disguised as a tech role.",
  },
  {
    id: "whatsapp_only",
    severity: "MEDIUM",
    weight: 15,
    label: "Chat-Only Hiring Channel",
    patterns: ["dm on whatsapp", "ping on telegram", "wa.me/", "t.me/", "no interview direct selection"],
    advice: "Direct selection without technical screening via chat is a major red flag.",
  },
  {
    id: "long_unpaid_bond",
    severity: "MEDIUM",
    weight: 20,
    label: "Unpaid Work + Bond Clause",
    patterns: ["unpaid", "zero stipend", "no stipend", "6 months bond", "forfeit experience letter"],
    advice: "Be cautious of long unpaid commitments paired with bond penalties.",
  },
];

let scamRules = [...SCAM_RULES];
let flaggedCompanyNames = ["technohack", "bharat intern", "coderscave", "oasis infobyte"];

let problemsState = [];
let activeCategory = "All";
let searchQuery = "";
let serverOnline = false;

async function loadScamConfig() {
  try {
    const resp = await fetch("/api/scam-signals", { cache: "no-store" });
    if (!resp.ok) return;
    const cfg = await resp.json();
    if (Array.isArray(cfg.rules) && cfg.rules.length) scamRules = cfg.rules;
    if (Array.isArray(cfg.known_flagged_examples)) flaggedCompanyNames = cfg.known_flagged_examples;
  } catch {
    // Offline defaults remain active
  }
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

// ---------------------------------------------------------------------------
// First-Page Problem Drop Window
// ---------------------------------------------------------------------------

async function loadProblems() {
  const modeBadge = document.getElementById("storage-mode-badge");
  try {
    const resp = await fetch("/api/problems", { cache: "no-store" });
    if (!resp.ok) throw new Error("API unavailable");
    const data = await resp.json();
    problemsState = Array.isArray(data.problems) ? data.problems : [];
    serverOnline = true;
    modeBadge.textContent = "Live Local Server Sync";
  } catch {
    try {
      const cached = localStorage.getItem(LOCAL_PROBLEMS_KEY);
      const parsed = cached ? JSON.parse(cached) : null;
      problemsState = Array.isArray(parsed) && parsed.length ? parsed : [...DEFAULT_PROBLEMS];
    } catch {
      problemsState = [...DEFAULT_PROBLEMS];
    }
    localStorage.setItem(LOCAL_PROBLEMS_KEY, JSON.stringify(problemsState));
    serverOnline = false;
    modeBadge.textContent = "Offline Browser Storage";
  }
  renderProblems();
}

function saveLocalProblems() {
  localStorage.setItem(LOCAL_PROBLEMS_KEY, JSON.stringify(problemsState));
}

function buildExportText(problem, kind) {
  if (kind === "issue") {
    return [
      `### Student Problem (${problem.id})`,
      `- **Title:** ${problem.title}`,
      `- **Category:** ${problem.category}`,
      `- **Platform:** ${problem.platform}`,
      `- **Urgency:** ${problem.urgency}`,
      `- **Votes:** ${problem.votes}`,
      "",
      "### Details",
      problem.description,
    ].join("\n");
  }
  const slug = problem.title
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 40) || "student-skill";
  return [
    `Create a new cross-platform CampusKit skill \`${slug}\` (Windows, macOS, Linux, Mobile).`,
    `Problem (${problem.id}): ${problem.title}`,
    `Category: ${problem.category} | Target: ${problem.platform}`,
    `Details: ${problem.description}`,
    `Deliverables: skills/${slug}/SKILL.md + CLI command in cli/campuskit.py + Web tab tool.`,
  ].join("\n");
}

function renderProblems() {
  const listEl = document.getElementById("problem-list");
  const filtered = problemsState.filter((p) => {
    const catOk = activeCategory === "All" || p.category === activeCategory;
    const q = searchQuery.trim().toLowerCase();
    const textOk =
      !q ||
      p.title.toLowerCase().includes(q) ||
      p.description.toLowerCase().includes(q) ||
      p.category.toLowerCase().includes(q);
    return catOk && textOk;
  });

  if (!filtered.length) {
    listEl.innerHTML = '<div class="muted">No matching problems yet — drop the first one on the left!</div>';
    return;
  }

  listEl.innerHTML = filtered
    .map((p) => {
      const statusCls = p.status === "Shipped" ? "status-shipped" : "status-open";
      const urgCls = p.urgency === "High" ? "urg-high" : "";
      return `
        <div class="prob-item">
          <button type="button" class="vote-btn" data-vote="${escapeHtml(p.id)}" title="Upvote this problem">
            <span>&#9650;</span>
            <span>${Number(p.votes || 0)}</span>
          </button>
          <div class="prob-main">
            <div class="prob-title">${escapeHtml(p.title)}</div>
            <div class="prob-meta">
              <span class="tag ${statusCls}">${escapeHtml(p.status || "Open")}</span>
              <span class="tag">${escapeHtml(p.category)}</span>
              <span class="tag">${escapeHtml(p.platform)}</span>
              <span class="tag ${urgCls}">${escapeHtml(p.urgency)}</span>
            </div>
            <div class="muted">${escapeHtml(p.description)}</div>
            <div class="prob-actions">
              <button type="button" class="mini-btn" data-export-skill="${escapeHtml(p.id)}">Generate Skill Prompt</button>
              <button type="button" class="mini-btn" data-export-issue="${escapeHtml(p.id)}">GitHub Issue Draft</button>
            </div>
          </div>
        </div>
      `;
    })
    .join("");
}

document.getElementById("problem-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    title: document.getElementById("prob-title").value.trim(),
    category: document.getElementById("prob-category").value,
    platform: document.getElementById("prob-platform").value,
    urgency: document.getElementById("prob-urgency").value,
    author: document.getElementById("prob-author").value.trim() || "Student",
    description: document.getElementById("prob-desc").value.trim(),
  };
  const fb = document.getElementById("prob-feedback");
  if (!payload.title || !payload.description) return;

  if (serverOnline) {
    try {
      const resp = await fetch("/api/problems", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (!resp.ok) {
        fb.textContent = data.error || "Could not submit problem.";
        return;
      }
      if (data.problem) {
        problemsState.unshift(data.problem);
        fb.textContent = `Saved (${data.problem.id}) to data/problems.json!`;
      }
    } catch {
      serverOnline = false;
    }
  }

  if (!serverOnline) {
    const newEntry = {
      ...payload,
      id: `prob-${101 + problemsState.length}`,
      votes: 1,
      status: "Open",
    };
    problemsState.unshift(newEntry);
    saveLocalProblems();
    fb.textContent = `Saved (${newEntry.id}) locally in browser!`;
  }

  e.target.reset();
  renderProblems();
  setTimeout(() => {
    fb.textContent = "";
  }, 3500);
});

document.getElementById("prob-search").addEventListener("input", (e) => {
  searchQuery = e.target.value;
  renderProblems();
});

document.getElementById("prob-filters").addEventListener("click", (e) => {
  const btn = e.target.closest(".chip");
  if (!btn) return;
  document.querySelectorAll("#prob-filters .chip").forEach((c) => c.classList.remove("active"));
  btn.classList.add("active");
  activeCategory = btn.dataset.cat;
  renderProblems();
});

document.getElementById("problem-list").addEventListener("click", async (e) => {
  const voteBtn = e.target.closest("[data-vote]");
  if (voteBtn) {
    const pid = voteBtn.dataset.vote;
    const item = problemsState.find((p) => p.id === pid);
    if (!item) return;
    item.votes = Number(item.votes || 0) + 1;
    renderProblems();
    if (serverOnline) {
      fetch("/api/problems/vote", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: pid }),
      }).catch(() => {});
    } else {
      saveLocalProblems();
    }
    return;
  }

  const skillBtn = e.target.closest("[data-export-skill]");
  const issueBtn = e.target.closest("[data-export-issue]");
  if (skillBtn || issueBtn) {
    const pid = (skillBtn || issueBtn).dataset[skillBtn ? "exportSkill" : "exportIssue"];
    const item = problemsState.find((p) => p.id === pid);
    if (!item) return;
    const isSkill = Boolean(skillBtn);
    const bodyText = buildExportText(item, isSkill ? "skill" : "issue");
    document.getElementById("modal-title").textContent = isSkill
      ? "AI Agent Skill Prompt"
      : "GitHub Issue Template";
    document.getElementById("modal-content").textContent = bodyText;
    const ghLink = document.getElementById("modal-gh-link");
    if (isSkill) {
      ghLink.classList.add("hidden");
    } else {
      const ghUrl = new URL("https://github.com/cypher-stark/campuskit/issues/new");
      ghUrl.searchParams.set("title", `[Problem] ${item.title}`);
      ghUrl.searchParams.set("body", bodyText);
      ghLink.href = ghUrl.toString();
      ghLink.classList.remove("hidden");
    }
    document.getElementById("modal-copy-status").textContent = "";
    document.getElementById("export-modal").classList.remove("hidden");
  }
});

document.getElementById("modal-close").addEventListener("click", () => {
  document.getElementById("export-modal").classList.add("hidden");
});

document.getElementById("modal-copy").addEventListener("click", async () => {
  const txt = document.getElementById("modal-content").textContent;
  const statusEl = document.getElementById("modal-copy-status");
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(txt);
    } else {
      throw new Error("Fallback copy");
    }
  } catch {
    const ta = document.createElement("textarea");
    ta.value = txt;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
  }
  statusEl.textContent = "Copied!";
});

// ---------------------------------------------------------------------------
// Workspace Tab Switching
// ---------------------------------------------------------------------------

const VALID_TABS = new Set(["pdf", "cgpa", "viva", "scam", "skills"]);

function activateTab(tabName, updateUrl = false) {
  if (!VALID_TABS.has(tabName)) tabName = "pdf";
  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((p) => {
    p.classList.toggle("active", p.id === `tab-${tabName}`);
  });
  document.querySelectorAll(".nav-link").forEach((link) => {
    link.classList.toggle("active", link.dataset.jumpTab === tabName);
  });
  if (updateUrl && window.history?.replaceState) {
    try {
      const next = new URL(window.location.href);
      next.searchParams.set("tab", tabName);
      window.history.replaceState(null, "", next.pathname + next.search + (window.location.hash || "#workspace"));
    } catch {
      // ignore URL update issues on file://
    }
  }
}

function syncTabFromUrl() {
  try {
    const params = new URLSearchParams(window.location.search);
    const hashRaw = window.location.hash.replace(/^#/, "").toLowerCase();
    const candidate =
      (params.get("tab") || "").toLowerCase() ||
      (hashRaw.startsWith("tab-") ? hashRaw.slice(4) : hashRaw);
    if (VALID_TABS.has(candidate)) {
      activateTab(candidate, false);
      if (hashRaw !== "problem-window") {
        document.getElementById("workspace")?.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }
  } catch {
    // ignore malformed URLs
  }
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => activateTab(btn.dataset.tab, true));
});

document.querySelectorAll("[data-jump-tab]").forEach((link) => {
  link.addEventListener("click", () => activateTab(link.dataset.jumpTab, true));
});

window.addEventListener("hashchange", syncTabFromUrl);
syncTabFromUrl();

// ---------------------------------------------------------------------------
// Pure-JS Client-Side PDF 1.4 JPEG-to-PDF Builder + Target-KB Search
// ---------------------------------------------------------------------------

function concatUint8(chunks) {
  const total = chunks.reduce((acc, c) => acc + c.length, 0);
  const out = new Uint8Array(total);
  let pos = 0;
  for (const chunk of chunks) {
    out.set(chunk, pos);
    pos += chunk.length;
  }
  return out;
}

function buildPdfFromJpegFrames(frames) {
  const enc = new TextEncoder();
  const objects = [new Uint8Array(), new Uint8Array()];
  const pageIds = [];

  frames.forEach((f, idx) => {
    const scale = Math.min(555 / Math.max(f.width, 1), 802 / Math.max(f.height, 1));
    const drawW = (f.width * scale).toFixed(2);
    const drawH = (f.height * scale).toFixed(2);
    const xOff = ((595 - Number(drawW)) / 2).toFixed(2);
    const yOff = ((842 - Number(drawH)) / 2).toFixed(2);

    const imgObjNum = objects.length + 1;
    const imgHeader = enc.encode(
      `<< /Type /XObject /Subtype /Image /Width ${f.width} /Height ${f.height} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${f.bytes.length} >>\nstream\n`
    );
    objects.push(concatUint8([imgHeader, f.bytes, enc.encode("\nendstream")]));

    const content = enc.encode(`q ${drawW} 0 0 ${drawH} ${xOff} ${yOff} cm /Im${idx} Do Q\n`);
    const contentObjNum = objects.length + 1;
    objects.push(concatUint8([enc.encode(`<< /Length ${content.length} >>\nstream\n`), content, enc.encode("endstream")]));

    const pageObjNum = objects.length + 1;
    pageIds.push(pageObjNum);
    objects.push(
      enc.encode(
        `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /XObject << /Im${idx} ${imgObjNum} 0 R >> >> /Contents ${contentObjNum} 0 R >>`
      )
    );
  });

  const kids = pageIds.map((id) => `${id} 0 R`).join(" ");
  objects[0] = enc.encode("<< /Type /Catalog /Pages 2 0 R >>");
  objects[1] = enc.encode(`<< /Type /Pages /Kids [ ${kids} ] /Count ${pageIds.length} >>`);

  const parts = [new Uint8Array([0x25, 0x50, 0x44, 0x46, 0x2d, 0x31, 0x2e, 0x34, 0x0a, 0x25, 0xe2, 0xe3, 0xcf, 0xd3, 0x0a])];
  let byteOffset = parts[0].length;
  const offsets = [0];

  objects.forEach((body, idx) => {
    offsets.push(byteOffset);
    const head = enc.encode(`${idx + 1} 0 obj\n`);
    const tail = enc.encode("\nendobj\n");
    parts.push(head, body, tail);
    byteOffset += head.length + body.length + tail.length;
  });

  const xrefPos = byteOffset;
  let xref = `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
  for (let i = 1; i < offsets.length; i++) {
    xref += `${String(offsets[i]).padStart(10, "0")} 00000 n \n`;
  }
  xref += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xrefPos}\n%%EOF\n`;
  parts.push(enc.encode(xref));
  return concatUint8(parts);
}

function loadImageElement(file) {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(url);
      resolve(img);
    };
    img.onerror = reject;
    img.src = url;
  });
}

async function renderImageFrame(img, maxDim, quality, cleanBoard) {
  const scale = Math.min(1, maxDim / Math.max(img.width, img.height));
  const w = Math.max(1, Math.round(img.width * scale));
  const h = Math.max(1, Math.round(img.height * scale));
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(img, 0, 0, w, h);

  if (cleanBoard) {
    const imgData = ctx.getImageData(0, 0, w, h);
    const d = imgData.data;
    let lumSum = 0;
    const pixelCount = d.length / 4;
    for (let i = 0; i < d.length; i += 4) {
      lumSum += 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
    }
    const meanLum = lumSum / Math.max(1, pixelCount);
    const whiteCut = Math.min(235, Math.max(145, meanLum * 0.96));
    for (let i = 0; i < d.length; i += 4) {
      const lum = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
      const norm = lum >= whiteCut ? 255 : Math.max(0, Math.min(255, ((lum - 20) / Math.max(1, whiteCut - 20)) * 225));
      d[i] = d[i + 1] = d[i + 2] = norm;
    }
    ctx.putImageData(imgData, 0, 0);
  }

  const blob = await new Promise((res) => canvas.toBlob(res, "image/jpeg", quality));
  if (!blob) throw new Error("Browser failed to encode JPEG frame.");
  const bytes = new Uint8Array(await blob.arrayBuffer());
  return { bytes, width: w, height: h };
}

document.getElementById("build-img-pdf-btn").addEventListener("click", async () => {
  const files = Array.from(document.getElementById("pdf-images-input").files || []);
  const statusEl = document.getElementById("img-pdf-status");
  if (!files.length) {
    statusEl.textContent = "Please choose at least one image first.";
    return;
  }

  const rawMaxKb = Number(document.getElementById("pdf-max-kb").value);
  const maxKb = Number.isFinite(rawMaxKb) && rawMaxKb >= 40 ? rawMaxKb : 250;
  const cleanBoard = document.getElementById("pdf-clean-board").checked;
  statusEl.textContent = "Processing images offline in browser...";

  try {
    const imgs = await Promise.all(files.map(loadImageElement));
    const targetBytes = maxKb * 1024;
    let finalPdf = null;
    let finalMeta = { quality: 0.75, dim: 1400 };

    for (const dim of [1600, 1200, 900, 680]) {
      let low = 0.2;
      let high = 0.9;
      let best = null;
      while (high - low >= 0.03) {
        const mid = Number(((low + high) / 2).toFixed(2));
        const frames = await Promise.all(imgs.map((im) => renderImageFrame(im, dim, mid, cleanBoard)));
        const candidate = buildPdfFromJpegFrames(frames);
        if (candidate.length <= targetBytes) {
          best = { pdf: candidate, quality: mid, dim };
          low = mid + 0.05;
        } else {
          high = mid - 0.05;
        }
      }
      if (best) {
        finalPdf = best.pdf;
        finalMeta = best;
        break;
      }
    }

    if (!finalPdf) {
      const frames = await Promise.all(imgs.map((im) => renderImageFrame(im, 550, 0.22, cleanBoard)));
      finalPdf = buildPdfFromJpegFrames(frames);
      finalMeta = { quality: 0.22, dim: 550 };
    }

    const blob = new Blob([finalPdf], { type: "application/pdf" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "campuskit-clean-submission.pdf";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 4000);

    const kb = (finalPdf.length / 1024).toFixed(1);
    const okFlag = finalPdf.length <= targetBytes ? "Under Limit" : "Minimum Reached";
    statusEl.innerHTML = `<strong>Done (${okFlag})!</strong> Downloaded ${files.length} page(s) as <code>${kb} KB</code> (Target: ${maxKb} KB, quality=${Math.round(finalMeta.quality * 100)}%).`;
  } catch (err) {
    statusEl.textContent = `Could not convert selected image(s): ${err.message || "Unsupported image format (use JPG/PNG/WebP)."}`;
  }
});

// PDF Inspector
document.getElementById("pdf-inspect-input").addEventListener("change", async (e) => {
  const file = e.target.files?.[0];
  const out = document.getElementById("pdf-inspect-output");
  if (!file) return;
  const buf = new Uint8Array(await file.arrayBuffer());
  const headText = new TextDecoder("latin1").decode(buf.slice(0, 16));
  const fullLatin = new TextDecoder("latin1").decode(buf);
  const verMatch = headText.match(/%PDF-(\d\.\d)/);
  const pageMatches = fullLatin.match(/\/Type\s*\/Page\b/g) || [];
  const kb = (buf.length / 1024).toFixed(2);
  out.innerHTML = `
    <strong>File:</strong> ${escapeHtml(file.name)}<br/>
    <strong>Size:</strong> ${kb} KB (${buf.length.toLocaleString()} bytes)<br/>
    <strong>PDF Version:</strong> ${verMatch ? verMatch[1] : "Unknown"} | <strong>Pages:</strong> ${Math.max(1, pageMatches.length)}<br/>
    <strong>Portal Checks:</strong>
    ${buf.length <= 250 * 1024 ? "Passes 250KB" : "Exceeds 250KB"} ·
    ${buf.length <= 500 * 1024 ? "Passes 500KB" : "Exceeds 500KB"}
  `;
});

// Lab Report Markdown Preview & Print
function updateLabPreview() {
  const title = document.getElementById("lab-title").value;
  const author = document.getElementById("lab-author").value;
  const course = document.getElementById("lab-course").value;
  const md = document.getElementById("lab-markdown").value;

  document.getElementById("preview-title").textContent = title;
  document.getElementById("preview-meta").textContent = `${author}  |  ${course}`;

  const html = md
    .split("\n")
    .map((line) => {
      const s = line.trim();
      if (s.startsWith("# ")) return `<h3>${escapeHtml(s.slice(2))}</h3>`;
      if (s.startsWith("## ")) return `<h4>${escapeHtml(s.slice(3))}</h4>`;
      if (s.startsWith("- ")) return `<div>&bull; ${escapeHtml(s.slice(2))}</div>`;
      if (!s) return "<br/>";
      return `<p style="margin:4px 0;">${escapeHtml(s)}</p>`;
    })
    .join("");
  document.getElementById("preview-body").innerHTML = html;
}

["lab-title", "lab-author", "lab-course", "lab-markdown"].forEach((id) => {
  document.getElementById(id).addEventListener("input", updateLabPreview);
});
updateLabPreview();

document.getElementById("print-lab-btn").addEventListener("click", () => {
  updateLabPreview();
  window.print();
});

// ---------------------------------------------------------------------------
// CGPA-ROI Optimizer
// ---------------------------------------------------------------------------

function runCgpaOptimizer() {
  const cur = Number(document.getElementById("cgpa-current").value);
  const comp = Number(document.getElementById("cgpa-completed").value);
  const target = Number(document.getElementById("cgpa-target").value);
  const rawCourses = document.getElementById("cgpa-courses").value;
  const out = document.getElementById("cgpa-output");

  const courses = rawCourses
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean)
    .map((pair) => {
      const [name, c] = pair.split(":");
      return { name: (name || "").trim(), credits: Number((c || "0").trim()) };
    })
    .filter((c) => c.name && c.credits > 0);

  if (!Number.isFinite(cur) || !Number.isFinite(target) || cur < 0 || cur > 10 || target < 0 || target > 10 || !Number.isFinite(comp) || comp < 0) {
    out.textContent = "CGPA must be between 0 and 10, and completed credits cannot be negative.";
    return;
  }
  if (!courses.length) {
    out.textContent = "Enter at least one course in Name:Credits format.";
    return;
  }

  const upcoming = courses.reduce((a, b) => a + b.credits, 0);
  const total = comp + upcoming;
  const reqSgpa = ((target * total - cur * comp) / upcoming).toFixed(3);
  const maxPossible = ((cur * comp + 10 * upcoming) / total).toFixed(3);
  const status =
    Number(reqSgpa) <= 0
      ? "ALREADY MET"
      : Number(reqSgpa) <= 9.0
      ? "ACHIEVABLE"
      : Number(reqSgpa) <= 10.0
      ? "STRETCH"
      : "MATHEMATICALLY IMPOSSIBLE (>10 SGPA)";

  const maxCred = Math.max(...courses.map((c) => c.credits));
  const bars = [...courses]
    .sort((a, b) => b.credits - a.credits)
    .map((c) => {
      const gain = (c.credits / total).toFixed(4);
      const pct = Math.round((c.credits / maxCred) * 100);
      return `
        <div style="margin-top:8px;">
          <div style="display:flex;justify-content:space-between;">
            <strong>${escapeHtml(c.name)} (${c.credits} cr)</strong>
            <span>+${gain} CGPA per +1 grade step</span>
          </div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
        </div>
      `;
    })
    .join("");

  out.innerHTML = `
    <div><strong>Status:</strong> ${status} &nbsp;|&nbsp; <strong>Required SGPA:</strong> ${Math.max(0, Number(reqSgpa))} &nbsp;|&nbsp; <strong>Max Possible CGPA:</strong> ${maxPossible}</div>
    ${bars}
  `;
}

document.getElementById("cgpa-run-btn").addEventListener("click", runCgpaOptimizer);
runCgpaOptimizer();

// ---------------------------------------------------------------------------
// VivaGrill Browser Scanner
// ---------------------------------------------------------------------------

document.getElementById("viva-run-btn").addEventListener("click", async () => {
  const folderFiles = Array.from(document.getElementById("viva-folder-input").files || []);
  const pasted = document.getElementById("viva-code-input").value;
  const out = document.getElementById("viva-output");

  let combinedText = pasted;
  const fileNames = [];
  const skipSegs = /(^|\/)(node_modules|\.git|\.venv|venv|dist|build|tests|__pycache__)(\/|$)/i;
  const eligible = folderFiles.filter((f) => !skipSegs.test(f.webkitRelativePath || f.name));
  for (const f of eligible.slice(0, 40)) {
    fileNames.push(f.webkitRelativePath || f.name);
    if (/\.(json|txt|py|js|ts|go|rs|sql|md)$/i.test(f.name) && f.size < 120000) {
      combinedText += `\n` + (await f.text());
    }
  }

  if (!combinedText.trim() && !fileNames.length) {
    out.textContent = "Select a project folder or paste manifest/code to scan.";
    return;
  }

  const questions = [
    "Why did you pick this architecture and data flow over a simpler monolith or file-based approach?",
    "If 1,000 students submit simultaneously, where is your first bottleneck or race condition?",
  ];
  if (/express|fastapi|flask|app\.(get|post)|router\./i.test(combinedText)) {
    questions.push("How do you validate malformed inputs, enforce payload size caps, and handle HTTP error status codes?");
  }
  if (/select\s+|insert\s+|sqlite|postgres|mongo|mongoose|prisma/i.test(combinedText)) {
    questions.push("Show where your queries are parameterized against injection and how concurrent writes behave.");
  }
  if (/jwt|bcrypt|oauth|password|session|token/i.test(combinedText)) {
    questions.push("How are credentials/tokens protected, rotated, and invalidated on logout or expiry?");
  }
  if (/(?:#|\/\/)\s*(?:TODO|FIXME)\b/.test(combinedText)) {
    questions.push("Your codebase contains unresolved TODO/FIXME markers — which edge cases are still missing?");
  }

  out.innerHTML = `
    <div><strong>Scanned Files:</strong> ${fileNames.length || "Pasted snippet"}</div>
    <ol style="margin:8px 0 0;padding-left:18px;">
      ${questions.map((q) => `<li style="margin-bottom:6px;">${escapeHtml(q)}</li>`).join("")}
    </ol>
  `;
});

// ---------------------------------------------------------------------------
// InternShield Scam Red-Flag Checker
// ---------------------------------------------------------------------------

function runScamCheck() {
  const text = document.getElementById("scam-text-input").value;
  const out = document.getElementById("scam-output");
  if (!text.trim()) {
    out.textContent = "Paste an internship description to check for red flags.";
    return;
  }

  const lowered = text.toLowerCase();
  let score = 0;
  const hits = [];
  for (const rule of scamRules) {
    const matched = rule.patterns.filter((p) => lowered.includes(p.toLowerCase()));
    if (matched.length) {
      score += Number(rule.weight || 15);
      hits.push({ ...rule, matched });
    }
  }
  const flaggedHits = flaggedCompanyNames.filter((name) => lowered.includes(name.toLowerCase()));
  if (flaggedHits.length) {
    score += 35;
    hits.push({
      id: "community_list",
      severity: "HIGH",
      label: "Matches Community-Flagged Name in Local List",
      matched: flaggedHits,
      advice: "Search r/Btechtards and r/developersIndia for student experiences before applying.",
    });
  }
  score = Math.min(100, score);
  const verdict = score >= 45 ? "HIGH RISK" : score >= 20 ? "VERIFY CAREFULLY" : "LOW RISK";

  out.innerHTML = `
    <div><strong>Verdict:</strong> ${verdict} (Risk Score: ${score}/100)</div>
    ${
      hits.length
        ? `<ul style="margin:8px 0 0;padding-left:18px;">${hits
            .map(
              (h) =>
                `<li><strong>${escapeHtml(h.label)}</strong> [${h.severity}] — matched: <code>${escapeHtml(
                  h.matched.join(", ")
                )}</code>. ${escapeHtml(h.advice)}</li>`
            )
            .join("")}</ul>`
        : '<div class="muted" style="margin-top:6px;">No automated scam heuristics triggered. Still verify company domain &amp; LinkedIn reviews.</div>'
    }
  `;
}

document.getElementById("scam-run-btn").addEventListener("click", runScamCheck);
document.getElementById("scam-sample-btn").addEventListener("click", () => {
  document.getElementById("scam-text-input").value =
    "Urgent Hiring! No interview direct selection. Pay Rs 499 registration fee for training kit & certificate. Ping on WhatsApp or send resume to hr.startup@gmail.com.";
  runScamCheck();
});

if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
  navigator.serviceWorker.register("sw.js").catch(() => {});
}

loadScamConfig();
loadProblems();

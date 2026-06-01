// ── File label update ──────────────────────────────────────────────────────────
function updateLabel(input) {
    const txt = document.getElementById("fileLabelText");
    txt.textContent = input.files.length ? input.files[0].name : "Choose a file";
}

// ── Upload ─────────────────────────────────────────────────────────────────────
async function uploadFile() {
    const file = document.getElementById("fileInput").files[0];
    const btn  = document.getElementById("uploadBtn");
    const txt  = document.getElementById("uploadText");
    const spin = document.getElementById("uploadSpinner");
    const stat = document.getElementById("uploadStatus");

    if (!file) { showStatus("Please select a file first.", "error"); return; }

    btn.disabled = true;
    txt.textContent = "Uploading…";
    spin.classList.remove("hidden");
    stat.className = "status-msg hidden";

    try {
        const fd = new FormData();
        fd.append("file", file);

        const res  = await fetch("/upload", { method: "POST", body: fd });
        const data = await res.json();

        if (!res.ok) throw new Error(data.detail || "Upload failed");
        showStatus("✓  " + data.message, "success");

    } catch (e) {
        showStatus("✗  " + e.message, "error");
    } finally {
        btn.disabled = false;
        txt.textContent = "Upload & Index";
        spin.classList.add("hidden");
    }
}

function showStatus(msg, type) {
    const el = document.getElementById("uploadStatus");
    el.textContent = msg;
    el.className   = "status-msg " + type;
}

// ── Enter key ──────────────────────────────────────────────────────────────────
function handleEnter(e) {
    if (e.key === "Enter") sendMessage();
}

// ── Send message ───────────────────────────────────────────────────────────────
async function sendMessage() {
    const input   = document.getElementById("query");
    const sendBtn = document.getElementById("sendBtn");
    const query   = input.value.trim();
    if (!query) return;

    removeEmpty();
    addBubble("user", query);
    input.value  = "";
    sendBtn.disabled = true;

    const typingId = addTyping();

    try {
        const res  = await fetch("/chat", {
            method:  "POST",
            headers: { "Content-Type": "application/json" },
            body:    JSON.stringify({ query })
        });

        const data = await res.json();
        removeEl(typingId);
        addBubble("bot", data.response || data.detail || "No response.");

    } catch (e) {
        removeEl(typingId);
        addBubble("bot", "⚠ Network error: " + e.message);
    } finally {
        sendBtn.disabled = false;
        input.focus();
    }
}

// ── Helpers ────────────────────────────────────────────────────────────────────
function removeEmpty() {
    const el = document.getElementById("emptyState");
    if (el) el.remove();
}

function addBubble(role, text) {
    const box = document.getElementById("chatBox");

    const row   = document.createElement("div");
    row.className = "msg-row " + role;

    const label = document.createElement("div");
    label.className   = "msg-label";
    label.textContent = role === "user" ? "You" : "Assistant";

    const bubble = document.createElement("div");
    bubble.className   = "bubble";
    bubble.textContent = text;

    row.appendChild(label);
    row.appendChild(bubble);
    box.appendChild(row);
    box.scrollTop = box.scrollHeight;
}

function addTyping() {
    const box = document.getElementById("chatBox");
    const id  = "typing-" + Date.now();

    const row = document.createElement("div");
    row.className = "msg-row bot";
    row.id = id;

    const label = document.createElement("div");
    label.className = "msg-label";
    label.textContent = "Assistant";

    const dots = document.createElement("div");
    dots.className = "typing-dots";
    dots.innerHTML = "<span></span><span></span><span></span>";

    row.appendChild(label);
    row.appendChild(dots);
    box.appendChild(row);
    box.scrollTop = box.scrollHeight;

    return id;
}

function removeEl(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}
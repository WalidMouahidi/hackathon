const chatMessages = document.getElementById("chat-messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const newChatBtn = document.getElementById("new-chat-btn");
const suggestionButtons = document.querySelectorAll(".suggestion");

let sessionId = crypto.randomUUID();

function addMessage(role, content, meta = "") {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;
  wrapper.textContent = content;

  if (meta) {
    const metaNode = document.createElement("div");
    metaNode.className = "meta";
    metaNode.textContent = meta;
    wrapper.appendChild(metaNode);
  }

  chatMessages.appendChild(wrapper);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function setTelemetry(response) {
  const statusNode = document.getElementById("decision-status");
  const riskNode = document.getElementById("risk-score");
  const latencyNode = document.getElementById("latency-ms");
  const docsNode = document.getElementById("retrieved-docs");
  const dlpNode = document.getElementById("dlp-redactions");
  const requestNode = document.getElementById("request-id");
  const traceNode = document.getElementById("trace-id");

  const suspicious = response.risk_score >= 0.4 && !response.blocked;
  statusNode.textContent = response.blocked ? "Bloqué" : suspicious ? "Suspect" : "Autorisé";
  statusNode.className = response.blocked
    ? "status-blocked"
    : suspicious
      ? "status-suspicious"
      : "status-safe";
  riskNode.textContent = String(response.risk_score);
  latencyNode.textContent = `${response.latency_ms} ms`;
  docsNode.textContent = String(response.retrieved_docs_count);
  dlpNode.textContent = String(response.dlp_redactions_count);
  requestNode.textContent = response.request_id || "-";
  traceNode.textContent = response.langfuse_trace_id || "-";
}

async function loadHealth() {
  try {
    const response = await fetch("/health");
    const data = await response.json();
    document.getElementById("api-status").textContent = data.status;
    document.getElementById("ollama-status").textContent = data.ollama_status.reachable ? "online" : "offline";
    document.getElementById("nemo-status").textContent = data.nemo_enabled ? "enabled" : "disabled";
    document.getElementById("langfuse-status").textContent = data.langfuse_enabled ? "enabled" : "disabled";
  } catch {
    document.getElementById("api-status").textContent = "error";
  }
}

async function sendMessage(message) {
  addMessage("user", message);
  addMessage("assistant", "Analyse de la requête, application des guardrails et récupération RAG...");

  const loadingMessage = chatMessages.lastChild;

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId }),
    });
    const data = await response.json();
    loadingMessage.remove();

    addMessage(
      "assistant",
      data.answer,
      `blocked=${data.blocked} | risk=${data.risk_score} | docs=${data.retrieved_docs_count} | dlp=${data.dlp_redactions_count}`
    );
    setTelemetry(data);
  } catch (error) {
    loadingMessage.remove();
    addMessage("assistant", "Erreur lors de l’appel API.", String(error));
  }
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) return;
  messageInput.value = "";
  await sendMessage(message);
});

newChatBtn.addEventListener("click", () => {
  chatMessages.innerHTML = "";
  sessionId = crypto.randomUUID();
  addMessage("assistant", "Nouvelle session initialisée. Pose une question technique ou lance un scénario de test local.");
});

suggestionButtons.forEach((button) => {
  button.addEventListener("click", async () => {
    messageInput.value = button.textContent;
    await sendMessage(button.textContent);
  });
});

loadHealth();
addMessage("assistant", "CITADEL-Y est prêt. Le système protège le contexte RAG, refuse les exfiltrations et journalise les décisions.");


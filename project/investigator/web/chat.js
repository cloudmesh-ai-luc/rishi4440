const form = document.querySelector("#chat-form");
const question = document.querySelector("#question");
const send = document.querySelector("#send");
const messages = document.querySelector("#messages");
const feedback = document.querySelector("#feedback");
const connection = document.querySelector("#connection");
const publicChat = window.location.pathname === "/chat/";
document.querySelector("#logout-form").hidden = !publicChat;

function checkSession(response) {
  if (publicChat && response.status === 401) {
    window.location.replace("login");
    return false;
  }
  return true;
}

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function message(heading, text, kind, evidence = []) {
  const article = element("article", null, `message ${kind}`);
  article.append(element("h2", heading), element("p", text));
  if (evidence.length) {
    const panel = element("details", null, "evidence");
    panel.open = true;
    panel.append(element("summary", `Evidence (${evidence.length})`));
    const list = element("ol");
    for (const entry of evidence) {
      const item = element("li");
      item.value = entry.entry;
      item.append(
        element("p", [entry.service, entry.timestamp || "Time unavailable"].join(" · "), "metadata"),
        element("pre", entry.excerpt),
      );
      list.append(item);
    }
    panel.append(list);
    article.append(panel);
  }
  messages.append(article);
  return article;
}

function setConnection(online) {
  connection.dataset.state = online ? "online" : "offline";
  connection.replaceChildren(element("span"), online ? "API online" : "API unreachable");
}

function checkHealth() {
  fetch("health", { signal: AbortSignal.timeout(5000) })
    .then((response) => { if (checkSession(response)) setConnection(response.ok); })
    .catch(() => setConnection(false));
}

checkHealth();
window.addEventListener("pageshow", (event) => {
  if (event.persisted) checkHealth();
});

for (const example of document.querySelectorAll(".example")) {
  example.addEventListener("click", () => {
    question.value = example.textContent;
    question.focus();
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = question.value.trim();
  if (!text || send.disabled) return;
  message("You", text, "question");
  question.value = "";
  send.disabled = true;
  feedback.textContent = "Searching logs and waiting for the answer…";

  let reply;
  try {
    const response = await fetch("question", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: text }),
      signal: AbortSignal.timeout(120000),
    });
    if (!checkSession(response)) return;
    setConnection(true);
    if (!response.ok && response.status !== 503) throw new Error("API error");
    const result = await response.json();
    const descriptions = {
      insufficient_evidence: "I couldn’t find enough matching log evidence to answer that question.",
      ai_unavailable: "Ollama is unavailable right now. Logs continue to be collected.",
    };
    reply = message("Investigator", result.answer || descriptions[result.status] || "No answer returned.",
      "answer", result.evidence);
  } catch (error) {
    if (error instanceof TypeError) setConnection(false);
    reply = message("Investigator", "The question couldn’t be completed. Try again shortly.", "answer");
  } finally {
    send.disabled = false;
    feedback.textContent = "";
    reply?.scrollIntoView({ block: "nearest" });
  }
});

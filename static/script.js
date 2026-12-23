// Change this to match your backend's chat endpoint.
// The page sends:   POST { "messages": [ { "role": "user" | "assistant", "content": "..." } ] }
// and expects back: { "reply": "..." }
const API_URL = "/api/chat";

const log = document.getElementById("log");
const scroller = document.getElementById("scroller");
const form = document.getElementById("form");
const input = document.getElementById("input");
const sendBtn = document.getElementById("send");

const chatHistory = []; // keeps the conversation so follow-up questions work
let busy = false;

// Make text safe to show as HTML
function escapeHtml(text) {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

// Turn the bot's reply into simple HTML: paragraphs, bullet lists and **bold**
function renderReply(text) {
  const lines = escapeHtml(text).split("\n");
  let html = "";
  let inList = false;
  let paragraph = [];

  function flushParagraph() {
    if (paragraph.length) {
      html += "<p>" + paragraph.join("<br>") + "</p>";
      paragraph = [];
    }
  }

  function closeList() {
    if (inList) {
      html += "</ul>";
      inList = false;
    }
  }

  for (const rawLine of lines) {
    const line = rawLine.trim();
    const bullet = line.match(/^[-*•]\s+(.*)/);

    if (bullet) {
      flushParagraph();
      if (!inList) {
        html += "<ul>";
        inList = true;
      }
      html += "<li>" + bullet[1] + "</li>";
    } else if (line === "") {
      flushParagraph();
      closeList();
    } else {
      closeList();
      paragraph.push(line);
    }
  }

  flushParagraph();
  closeList();

  return html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
}

// Add a message bubble to the chat window
function addMessage(role, text, extraClass) {
  const bubble = document.createElement("div");
  bubble.className = "msg " + (role === "user" ? "user" : "bot");
  if (extraClass) bubble.classList.add(extraClass);

  if (role === "user") {
    bubble.textContent = text;
  } else {
    bubble.innerHTML = renderReply(text);
  }

  log.appendChild(bubble);
  scroller.scrollTop = scroller.scrollHeight;
  return bubble;
}


async function ask(question) {
  question = question.trim();
  if (busy || !question) return;

  busy = true;
  sendBtn.disabled = true;

  
  const empty = document.getElementById("empty");
  if (empty) empty.remove();

  addMessage("user", question);
  chatHistory.push({ role: "user", content: question });

  input.value = "";
  input.style.height = "auto";

  const typing = addMessage("assistant", "Thinking…", "typing");

  let serverError = ""; // message sent by the server, if any

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      // only your recent questions, so long chats stay under the size limit
      body: JSON.stringify({ messages: chatHistory.filter(m => m.role === "user").slice(-8) }),
      signal: AbortSignal.timeout(10000) // give up after 10 seconds
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok || !data.reply) {
      serverError = data.error || "";
      throw new Error("Server returned " + response.status);
    }

    typing.remove();
    addMessage("assistant", data.reply);
    chatHistory.push({ role: "assistant", content: data.reply });
  } catch (error) {
    typing.remove();
    chatHistory.pop();
    input.value = question; // keep the question so it can be sent again
    addMessage(
      "assistant",
      serverError || "Couldn’t get an answer. Check your connection and try again.",
      "error"
    );
  } finally {
    busy = false;
    sendBtn.disabled = false;
    input.focus();
  }
}

// Send button
form.addEventListener("submit", function (event) {
  event.preventDefault();
  ask(input.value);
});

// Enter sends, Shift+Enter adds a new line
input.addEventListener("keydown", function (event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    ask(input.value);
  }
});

// Make the text box grow as the person types
input.addEventListener("input", function () {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 160) + "px";
});

// Starter question buttons
document.querySelectorAll(".starters button").forEach(function (button) {
  button.addEventListener("click", function () {
    ask(button.textContent);
  });
});
// Grab the HTML elements we need to work with
const chat = document.getElementById("chat");
const input = document.getElementById("message");
const button = document.getElementById("send");

// Where our FastAPI backend lives
const BACKEND = "http://127.0.0.1:8000/chat";

// Adds one message bubble to the chat window
function addMessage(text, who, sources) {
  const div = document.createElement("div");
  div.className = "msg " + who;        // e.g. "msg user" or "msg bot"
  div.textContent = text;

  // If the backend sent sources, list them under the reply
  if (sources && sources.length) {
    const src = document.createElement("div");
    src.className = "sources";
    src.textContent = "📖 Sources: " + sources.join("; ");
    div.appendChild(src);
  }

  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;  // auto-scroll to newest
  return div;
}

// Runs when the user sends a question
async function send() {
  const message = input.value.trim();
  if (!message) return;                // ignore empty input

  addMessage(message, "user");         // show what the user typed
  input.value = "";

  const pending = addMessage("Thinking...", "bot pending");

  try {
    // Call the backend, exactly like the curl test did
    const res = await fetch(BACKEND, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message }),
    });
    const data = await res.json();     // { "reply": "...", "sources": [...] }
    pending.remove();
    addMessage(data.reply, "bot", data.sources);
  } catch (e) {
    pending.remove();
    addMessage("⚠️ Couldn't reach the server. Is it running on port 8000?", "bot");
  }
}

// Wire up the button and the Enter key
button.addEventListener("click", send);
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter") send();
});

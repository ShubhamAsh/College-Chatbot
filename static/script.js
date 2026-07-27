const chat = document.getElementById("chat");
const composer = document.getElementById("composer");
const input = document.getElementById("input");

let scrollHideTimer;
chat.addEventListener("scroll", () => {
  chat.classList.add("is-scrolling");
  clearTimeout(scrollHideTimer);
  scrollHideTimer = setTimeout(() => {
    chat.classList.remove("is-scrolling");
  }, 900);
});

const botAvatarHTML = `
  <div class="avatar">
    <svg viewBox="0 0 24 24" class="icon-sparkle" aria-hidden="true">
      <path d="M12 2 L14 9 L21 11 L14 13 L12 20 L10 13 L3 11 L10 9 Z" fill="currentColor"/>
    </svg>
  </div>
`;

function toTitleCase(str) {
  return str.replace(/\w\S*/g, (t) => t[0].toUpperCase() + t.slice(1).toLowerCase());
}

function addMessage(text, sender, tag) {
  const wrap = document.createElement("div");
  wrap.className = `msg msg--${sender}`;

  if (sender === "bot") {
    wrap.insertAdjacentHTML("beforeend", botAvatarHTML);
  }

  const body = document.createElement("div");
  body.className = "msg__body";

  const bubble = document.createElement("p");
  bubble.className = "msg__text";
  bubble.textContent = text;
  body.appendChild(bubble);

  if (sender === "bot" && tag) {
    const label = document.createElement("span");
    label.className = "msg__tag";
    label.textContent = toTitleCase(tag.replace(/_/g, " "));
    body.appendChild(label);
  }

  wrap.appendChild(body);
  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
  return wrap;
}

function addTyping() {
  const wrap = document.createElement("div");
  wrap.className = "msg msg--bot";
  wrap.insertAdjacentHTML("beforeend", botAvatarHTML);

  const body = document.createElement("div");
  body.className = "msg__body";
  body.innerHTML = `
    <div class="msg__text typing-dots">
      <span class="typing-dot"></span>
      <span class="typing-dot"></span>
      <span class="typing-dot"></span>
    </div>
  `;
  wrap.appendChild(body);

  chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
  return wrap;
}

function wait(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function sendMessage(message) {
  addMessage(message, "user");
  const typingEl = addTyping();

  try {
    const [res] = await Promise.all([
      fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      }),
      wait(450), // keeps the typing indicator visible briefly, even on instant replies
    ]);
    const data = await res.json();
    typingEl.remove();

    if (res.ok) {
      addMessage(data.reply, "bot", data.matched_tag);
    } else {
      addMessage("Something went wrong. Please try again.", "bot");
    }
  } catch (err) {
    typingEl.remove();
    addMessage("Couldn't reach the server. Please check your connection.", "bot");
  }
}

composer.addEventListener("submit", (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  sendMessage(message);
});

document.querySelectorAll(".topic").forEach((btn) => {
  btn.addEventListener("click", () => {
    sendMessage(btn.dataset.question);
  });
});
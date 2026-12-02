const STORAGE_KEY = "chatbot.conversations.v1";
const MAX_CONTEXT_MESSAGES = 40;
const sidebar = document.querySelector("#sidebar");
const sidebarBackdrop = document.querySelector("#sidebar-backdrop");
const chatList = document.querySelector("#chat-list");
const conversation = document.querySelector("#conversation");
const welcome = document.querySelector("#welcome");
const messagesContainer = document.querySelector("#messages");
const composer = document.querySelector("#composer");
const messageInput = document.querySelector("#message-input");
const sendButton = document.querySelector("#send-button");
const errorMessage = document.querySelector("#error-message");

let chats = loadChats();
let activeChatId = null;
let isBusy = false;

function loadChats() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (!saved) return [];
    const parsed = JSON.parse(saved);
    if (!Array.isArray(parsed)) throw new Error("Formato de historial inválido.");
    return parsed.filter(
      (chat) =>
        chat &&
        typeof chat.id === "string" &&
        typeof chat.title === "string" &&
        Array.isArray(chat.messages) &&
        chat.messages.every(
          (message) =>
            message &&
            ["user", "assistant"].includes(message.role) &&
            typeof message.content === "string",
        ),
    );
  } catch (error) {
    console.error("No se pudo leer el historial local.", error);
    showError("No se pudo cargar el historial guardado en este navegador.");
    return [];
  }
}

function saveChats() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(chats));
  } catch (error) {
    console.error("No se pudo guardar el historial local.", error);
    showError("No se pudo guardar el historial. Revisa el espacio disponible en el navegador.");
  }
}

function activeChat() {
  return chats.find((chat) => chat.id === activeChatId) || null;
}

function makeChat() {
  const chat = {
    id: crypto.randomUUID(),
    title: "Nuevo chat",
    messages: [],
    updatedAt: Date.now(),
    error: "",
  };
  chats.unshift(chat);
  activeChatId = chat.id;
  return chat;
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function clearError() {
  errorMessage.textContent = "";
  errorMessage.hidden = true;
}

function renderChatList() {
  chatList.replaceChildren();
  const orderedChats = [...chats].sort((a, b) => b.updatedAt - a.updatedAt);
  for (const chat of orderedChats) {
    const item = document.createElement("button");
    item.className = `chat-item${chat.id === activeChatId ? " active" : ""}`;
    item.type = "button";
    item.textContent = chat.title;
    item.title = chat.title;
    item.addEventListener("click", () => {
      activeChatId = chat.id;
      clearError();
      render();
      closeSidebar();
    });
    chatList.append(item);
  }
}

function appendMessage(role, content) {
  const row = document.createElement("article");
  row.className = `message-row ${role}`;

  if (role === "assistant") {
    const avatar = document.createElement("span");
    avatar.className = "assistant-avatar";
    avatar.setAttribute("aria-label", "Asistente");
    avatar.textContent = "✳";
    row.append(avatar);
  }

  const bubble = document.createElement("div");
  bubble.className = "message-content";
  bubble.textContent = content;
  row.append(bubble);
  messagesContainer.append(row);
  return row;
}

function renderMessages() {
  const chat = activeChat();
  const hasMessages = Boolean(chat && chat.messages.length);
  welcome.hidden = hasMessages;
  messagesContainer.replaceChildren();
  if (!chat) return;

  for (const message of chat.messages) {
    appendMessage(message.role, message.content);
  }

  if (isBusy) {
    const pending = appendMessage("assistant", "");
    pending.querySelector(".message-content").innerHTML =
      '<span class="typing-indicator" aria-label="El asistente está escribiendo"><i></i><i></i><i></i></span>';
  }

  if (chat.error) {
    const error = document.createElement("div");
    error.className = "reply-error";
    error.setAttribute("role", "alert");
    const text = document.createElement("span");
    text.textContent = chat.error;
    const retry = document.createElement("button");
    retry.type = "button";
    retry.textContent = "Reintentar";
    retry.addEventListener("click", () => requestReply(chat));
    error.append(text, retry);
    messagesContainer.append(error);
  }
}

function render() {
  renderChatList();
  renderMessages();
  sendButton.disabled = isBusy;
  messageInput.disabled = isBusy;
  conversation.scrollTop = conversation.scrollHeight;
}

function closeSidebar() {
  sidebar.classList.remove("open");
  sidebarBackdrop.classList.remove("visible");
}

function setBusy(value) {
  isBusy = value;
  sendButton.disabled = value;
  messageInput.disabled = value;
  renderMessages();
  conversation.scrollTop = conversation.scrollHeight;
}

async function requestReply(chat) {
  if (isBusy) return;
  clearError();
  chat.error = "";
  setBusy(true);
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: chat.messages.slice(-MAX_CONTEXT_MESSAGES) }),
    });
    let data;
    try {
      data = await response.json();
    } catch {
      if (response.status === 404) {
        throw new Error(
          "No se encontró la API. Inicia Chatbot desde PowerShell y abre http://127.0.0.1:5001.",
        );
      }
      throw new Error(`El servidor devolvió una respuesta inválida (${response.status}).`);
    }
    if (!response.ok) {
      const detail =
        data && typeof data.error === "string"
          ? data.error
          : `El servidor respondió con un error (${response.status}).`;
      throw new Error(detail);
    }
    if (!data || typeof data.reply !== "string" || !data.reply.trim()) {
      throw new Error("El servidor no devolvió una respuesta válida. Abre http://127.0.0.1:5001.");
    }

    chat.messages.push({ role: "assistant", content: data.reply });
    chat.updatedAt = Date.now();
    saveChats();
  } catch (error) {
    console.error("No se pudo obtener la respuesta del asistente.", error);
    chat.error =
      error instanceof TypeError
        ? "No fue posible conectar con el servidor. Comprueba que el chatbot esté en ejecución."
        : error.message;
  } finally {
    setBusy(false);
    render();
  }
}

async function sendMessage(content) {
  const text = content.trim();
  if (!text || isBusy) return;
  clearError();
  let chat = activeChat();
  if (!chat) chat = makeChat();

  chat.messages.push({ role: "user", content: text });
  if (chat.messages.length === 1) {
    chat.title = text.length > 36 ? `${text.slice(0, 36).trimEnd()}…` : text;
  }
  chat.updatedAt = Date.now();
  chat.error = "";
  messageInput.value = "";
  resizeInput();
  saveChats();
  render();
  await requestReply(chat);
}

function resizeInput() {
  messageInput.style.height = "auto";
  messageInput.style.height = `${Math.min(messageInput.scrollHeight, 200)}px`;
}

document.querySelector("#new-chat").addEventListener("click", () => {
  activeChatId = null;
  clearError();
  closeSidebar();
  render();
  messageInput.focus();
});

document.querySelector("#open-sidebar").addEventListener("click", () => {
  sidebar.classList.add("open");
  sidebarBackdrop.classList.add("visible");
});
document.querySelector("#close-sidebar").addEventListener("click", closeSidebar);
sidebarBackdrop.addEventListener("click", closeSidebar);

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt || ""));
});

composer.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(messageInput.value);
});

messageInput.addEventListener("input", resizeInput);
messageInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    composer.requestSubmit();
  }
});

render();

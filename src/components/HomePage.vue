<template>
  <div class="app-container">
    <div class="menu-bar">
      <svg
        xmlns="http://www.w3.org/2000/svg"
        fill="none"
        viewBox="0 0 24 24"
        stroke-width="1.5"
        stroke="currentColor"
        class="icon"
        title="Menu"
        @click="showSidebar = !showSidebar"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          d="M3.75 6.75h16.5M3.75 12h16.5m-16.5 5.25h16.5"
        />
      </svg>
      <div class="spacer"></div>
      <div
        title="Show settings"
        @click="showModal = true"
        class="settings-icon"
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
          stroke-width="1.5"
          stroke="currentColor"
          aria-hidden="true"
          class="h-6 w-6 text-gray-500 cursor-pointer hover:text-blue-600"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            d="M9.594 3.94c.09-.542.56-.94 1.11-.94h2.593c.55 0 1.02.398 1.11.94l.213 1.281c.063.374.313.686.645.87.074.04.147.083.22.127.325.196.72.257 1.075.124l1.217-.456a1.125 1.125 0 0 1 1.37.49l1.296 2.247a1.125 1.125 0 0 1-.26 1.431l-1.003.827c-.293.241-.438.613-.43.992a7.723 7.723 0 0 1 0 .255c-.008.378.137.75.43.991l1.004.827c.424.35.534.955.26 1.43l-1.298 2.247a1.125 1.125 0 0 1-1.369.491l-1.217-.456c-.355-.133-.75-.072-1.076.124a6.47 6.47 0 0 1-.22.128c-.331.183-.581.495-.644.869l-.213 1.281c-.09.543-.56.94-1.11.94h-2.594c-.55 0-1.019-.398-1.11-.94l-.213-1.281c-.062-.374-.312-.686-.644-.87a6.52 6.52 0 0 1-.22-.127c-.325-.196-.72-.257-1.076-.124l-1.217.456a1.125 1.125 0 0 1-1.369-.49l-1.297-2.247a1.125 1.125 0 0 1 .26-1.431l1.004-.827c.292-.24.437-.613.43-.991a6.932 6.932 0 0 1 0-.255c.007-.38-.138-.751-.43-.992l-1.004-.827a1.125 1.125 0 0 1-.26-1.43l1.297-2.247a1.125 1.125 0 0 1 1.37-.491l1.216.456c.356.133.751.072 1.076-.124.072-.044.146-.086.22-.128.332-.183.582-.495.644-.869l.214-1.28Z"
          />
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z"
          />
        </svg>
      </div>
    </div>

    <div class="main-area">
      <div class="sidebar" v-if="showSidebar">
        <a href="#" class="new-chat-link" @click.prevent="startNewChat">New Chat</a>
      </div>

      <div class="chat-container">
        <div class="message-list">
          <div
            v-for="(message, index) in messages"
            :key="index"
            :class="['message', message.sender]"
          >
            <div v-html="message.text"></div>
          </div>
        </div>
        <div class="input-area">
          <input
            type="text"
            v-model="newMessage"
            @keyup.enter="sendMessage"
            placeholder="Type a message..."
          />
          <button :disabled="newMessage.trim() === ''" @click="sendMessage">
            Send
          </button>
        </div>
      </div>
    </div>

    <!-- Modal -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal-content">
        <div>
          <p>Enter API Key</p>
          <div class="input-area">
            <input type="text" placeholder="Enter API Key" />
          </div>
        </div>
        <button @click="showModal = false">Close</button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      messages: [],
      newMessage: '',
      showModal: false,
      showSidebar: true,
    };
  },
  methods: {
  startNewChat() {
    this.messages = [];
    this.newMessage = '';
  },

  async sendMessage() {
    if (this.newMessage.trim() === '') return;

    const userMessage = this.newMessage.trim();
    this.messages.push({ text: userMessage, sender: 'user' });
    this.newMessage = '';

    try {
      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: userMessage }),
      });

      if (!response.ok) {
        throw new Error("Server error");
      }

      const data = await response.json();
      const botResponse = data.answer || "No response from model.";

      // push empty bot message
      this.messages.push({ text: '', sender: 'bot' });

      // typing effect
      this.typeWriterEffect(botResponse);

    } catch (error) {
      console.error("Error:", error);
      this.messages.push({
        text: "Error: Unable to contact server.",
        sender: 'bot',
      });
    }
  },

  // ✅ ADD THIS METHOD
  typeWriterEffect(fullText) {
    const botMessage = this.messages[this.messages.length - 1];
    let index = 0;
    const speed = 10; // typing speed (lower = faster)

    const interval = setInterval(() => {
      if (index < fullText.length) {
        botMessage.text += fullText.charAt(index);
        index++;
      } else {
        clearInterval(interval);
      }
    }, speed);
  }
}
};
</script>

<style scoped>
/* RESET BROWSER DEFAULTS */
:global(body, html) {
  margin: 0;
  padding: 0;
  height: 100%;
  overflow: hidden;
}

/* App uses entire viewport */
.app-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
}

.menu-bar {
  display: flex;
  align-items: center;
  padding: 16px;
  background-color: #f5f5f5;
  border-bottom: 1px solid #ccc;
}

.spacer {
  flex: 1;
}

.icon {
  height: 24px;
  width: 24px;
  color: #6b7280;
  cursor: pointer;
  transition: color 0.3s ease;
}

.icon:hover {
  color: #2563eb;
}

.settings-icon svg {
  width: 24px;
  height: 24px;
  transition: color 0.3s ease;
  color: #6b7280;
}

.settings-icon svg:hover {
  color: #2563eb;
}

/* Main area below menu */
.main-area {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.sidebar {
  width: 280px;
  background-color: #f5f5f5;
  border-right: 1px solid #ccc;
  padding: 20px;
  flex-shrink: 0;
  box-sizing: border-box;
  transition: all 0.3s ease;
}

.new-chat-link {
  color: #6b7280;
  font-weight: bold;
  text-decoration: none;
  cursor: pointer;
  transition: color 0.3s ease;
}

.new-chat-link:hover {
  color: #2563eb;
}

/* Chat area */
.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* Scrollable message list */
.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
  box-sizing: border-box;
}

/* Messages */
.message {
  padding: 8px 12px;
  margin-bottom: 5px;
  border-radius: 5px;
  max-width: 70%;
}

.message.user {
  background-color: #dcf8c6;
  align-self: flex-end;
}

.message.bot {
  background-color: #ece5dd;
  align-self: flex-start;
}

/* Input section */
.input-area {
  display: flex;
  padding: 10px;
  flex-shrink: 0;
  box-sizing: border-box;
}

input[type='text'] {
  flex: 1;
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 5px;
}

button {
  padding: 8px 12px;
  margin-left: 10px;
  border: none;
  background-color: #24a0ed;
  color: white;
  border-radius: 5px;
  cursor: pointer;
}

button:disabled {
  background-color: #9ac5f3;
  cursor: not-allowed;
}

/* Modal styles */
.modal-overlay {
  position: fixed;
  inset: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 999;
}

.modal-content {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}
.modal-content div {
  text-align: left;
  margin: 0 0 10px;
  font-size: 1.1rem;
}

.hidden {
  display: none;
}

</style>

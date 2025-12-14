// src/logic/chatLogic.js
export default function useChatScript() {
    return {
      data() {
        return {
          messages: [],
          newMessage: '',
          showModal: false
        };
      },
      methods: {
        startNewChat() {
          this.messages = [];
          this.newMessage = '';
        },
        sendMessage() {
          if (this.newMessage.trim() !== '') {
            this.messages.push({ text: this.newMessage, sender: 'user' });
            setTimeout(() => {
              this.messages.push({ text: `Echo: ${this.newMessage}`, sender: 'bot' });
            }, 500);
            this.newMessage = '';
          }
        }
      }
    };
  }
  
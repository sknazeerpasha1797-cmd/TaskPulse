/* TaskPulse WebSockets Client Connection Manager */

document.addEventListener('DOMContentLoaded', () => {
  initNotificationWebSocket();
  initProjectChatWebSocket();
  initKanbanWebSocket();
});

// 1. Live Notifications WebSocket
function initNotificationWebSocket() {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/ws/notifications/`;
  
  try {
    const socket = new WebSocket(wsUrl);

    socket.onmessage = (e) => {
      const data = jsonParseSafe(e.data);
      if (data && data.type === 'notification') {
        // Show Toast
        showToast(`🔔 ${data.title}: ${data.message}`, 'info');

        // Increment badge count
        const badge = document.querySelector('.notification-badge');
        if (badge) {
          let current = parseInt(badge.innerText || '0', 10);
          badge.innerText = current + 1;
          badge.style.display = 'flex';
        }

        // Prepend to dropdown list
        const list = document.querySelector('.notification-list');
        if (list) {
          const item = document.createElement('a');
          item.href = data.link || '#';
          item.className = 'notification-item';
          item.innerHTML = `
            <div>
              <div style="font-weight:600; font-size:0.85rem;">${data.title}</div>
              <div style="font-size:0.8rem; color:var(--text-secondary);">${data.message}</div>
              <div style="font-size:0.7rem; color:var(--text-muted); margin-top:4px;">Just now</div>
            </div>
          `;
          list.prepend(item);
        }
      }
    };
  } catch (err) {
    console.log('Notification WebSocket connection failed:', err);
  }
}

// 2. Real-Time Project Team Chat WebSocket
function initProjectChatWebSocket() {
  const chatContainer = document.getElementById('chatMessagesContainer');
  if (!chatContainer) return;

  const projectId = chatContainer.getAttribute('data-project-id');
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/ws/chat/${projectId}/`;

  try {
    const chatSocket = new WebSocket(wsUrl);

    chatSocket.onmessage = (e) => {
      const data = jsonParseSafe(e.data);
      if (data && data.type === 'chat_message') {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'chat-message glass-panel';
        msgDiv.style.padding = '12px 16px';
        msgDiv.style.marginBottom = '12px';
        msgDiv.style.maxWidth = '75%';
        
        msgDiv.innerHTML = `
          <div style="display:flex; align-items:center; gap:8px; margin-bottom:6px;">
            <img src="${data.sender_avatar}" style="width:24px; height:24px; border-radius:50%;">
            <span style="font-weight:600; font-size:0.85rem;">${data.sender_name}</span>
            <span style="font-size:0.7rem; color:var(--text-muted);">${data.timestamp}</span>
          </div>
          <div style="font-size:0.9rem;">${data.message}</div>
        `;
        chatContainer.appendChild(msgDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
      }
    };

    const chatForm = document.getElementById('chatForm');
    const chatInput = document.getElementById('chatInput');

    if (chatForm && chatInput) {
      chatForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const msg = chatInput.value.trim();
        if (msg && chatSocket.readyState === WebSocket.OPEN) {
          chatSocket.send(JSON.stringify({ 'message': msg }));
          chatInput.value = '';
        }
      });
    }
  } catch (err) {
    console.log('Chat WebSocket error:', err);
  }
}

// 3. Real-Time Kanban WebSocket
function initKanbanWebSocket() {
  const kanbanBoard = document.querySelector('.kanban-board-container');
  if (!kanbanBoard) return;

  const projectId = kanbanBoard.getAttribute('data-project-id');
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsUrl = `${protocol}//${window.location.host}/ws/kanban/${projectId}/`;

  try {
    window.kanbanSocket = new WebSocket(wsUrl);

    window.kanbanSocket.onmessage = (e) => {
      const data = jsonParseSafe(e.data);
      if (data && data.type === 'card_moved') {
        const card = document.querySelector(`.kanban-card[data-task-id="${data.task_id}"]`);
        const targetColumn = document.querySelector(`.column-cards[data-status="${data.new_status}"]`);

        if (card && targetColumn) {
          targetColumn.appendChild(card);
          showToast(`${data.actor_name} moved task card`, 'info');
        }
      }
    };
  } catch (err) {
    console.log('Kanban WebSocket error:', err);
  }
}

function jsonParseSafe(str) {
  try { return JSON.parse(str); } catch (e) { return null; }
}

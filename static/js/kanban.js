/* TaskPulse Kanban Drag & Drop Engine */

document.addEventListener('DOMContentLoaded', () => {
  initKanbanDragAndDrop();
  initTaskDetailModal();
  initQuickCreateTask();
});

let draggedCard = null;

function initKanbanDragAndDrop() {
  const cards = document.querySelectorAll('.kanban-card');
  const columns = document.querySelectorAll('.column-cards');

  cards.forEach(card => {
    addCardDragEvents(card);
  });

  columns.forEach(column => {
    column.addEventListener('dragover', (e) => {
      e.preventDefault();
      column.classList.add('drag-over');
    });

    column.addEventListener('dragleave', () => {
      column.classList.remove('drag-over');
    });

    column.addEventListener('drop', (e) => {
      e.preventDefault();
      column.classList.remove('drag-over');
      
      if (draggedCard) {
        column.appendChild(draggedCard);
        const taskId = draggedCard.getAttribute('data-task-id');
        const newStatus = column.getAttribute('data-status');
        
        updateTaskStatus(taskId, newStatus);
      }
    });
  });
}

function addCardDragEvents(card) {
  card.addEventListener('dragstart', () => {
    draggedCard = card;
    card.style.opacity = '0.5';
  });

  card.addEventListener('dragend', () => {
    draggedCard = null;
    card.style.opacity = '1';
  });
}

// AJAX Status Update
function updateTaskStatus(taskId, newStatus) {
  fetch(`/tasks/api/${taskId}/move/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: `status=${newStatus}`
  })
  .then(res => res.json())
  .then(data => {
    if (data.status === 'success') {
      showToast('Task status updated', 'success');
      
      // Update column card counters
      updateColumnCounts();

      // Broadcast WebSocket event if socket exists
      if (window.kanbanSocket && window.kanbanSocket.readyState === WebSocket.OPEN) {
        window.kanbanSocket.send(JSON.stringify({
          'action': 'card_moved',
          'task_id': taskId,
          'new_status': newStatus
        }));
      }
    }
  })
  .catch(err => console.error('Kanban move error:', err));
}

function updateColumnCounts() {
  document.querySelectorAll('.kanban-column').forEach(col => {
    const status = col.querySelector('.column-cards').getAttribute('data-status');
    const count = col.querySelectorAll('.kanban-card').length;
    const badge = col.querySelector('.card-count-badge');
    if (badge) badge.innerText = count;
  });
}

// Task Detail Modal AJAX Loader
function initTaskDetailModal() {
  const modalBackdrop = document.getElementById('taskModalBackdrop');
  const closeBtn = document.getElementById('closeTaskModalBtn');

  if (closeBtn && modalBackdrop) {
    closeBtn.addEventListener('click', () => {
      modalBackdrop.classList.remove('show');
    });
  }

  document.addEventListener('click', (e) => {
    const card = e.target.closest('.kanban-card');
    if (card && !e.target.closest('.card-action-btn')) {
      const taskId = card.getAttribute('data-task-id');
      openTaskModal(taskId);
    }
  });
}

function openTaskModal(taskId) {
  const modalBackdrop = document.getElementById('taskModalBackdrop');
  if (!modalBackdrop) return;

  fetch(`/tasks/api/${taskId}/`)
    .then(res => res.json())
    .then(task => {
      document.getElementById('modalTaskTitle').innerText = task.title;
      document.getElementById('modalTaskProject').innerText = task.project_name;
      document.getElementById('modalTaskDescription').innerText = task.description || 'No description provided.';
      document.getElementById('modalTaskPriority').innerText = task.priority;
      document.getElementById('modalTaskDueDate').innerText = task.due_date || 'None';
      
      // Render Checklist
      const checklistContainer = document.getElementById('modalChecklistContainer');
      if (checklistContainer) {
        checklistContainer.innerHTML = task.checklist_items.map(item => `
          <div class="checklist-item">
            <input type="checkbox" ${item.is_completed ? 'checked' : ''} onchange="toggleChecklistItem(${item.id})">
            <span style="${item.is_completed ? 'text-decoration: line-through;' : ''}">${item.text}</span>
          </div>
        `).join('');
      }

      // Render Comments
      const commentsContainer = document.getElementById('modalCommentsContainer');
      if (commentsContainer) {
        commentsContainer.innerHTML = task.comments.map(c => `
          <div class="comment-bubble" style="margin-bottom: 12px; padding: 10px; border-radius: 8px; background: rgba(255,255,255,0.05);">
            <div style="font-weight: 600; font-size: 0.85rem; color: var(--accent-blue);">${c.author_username} <span style="font-size:0.75rem; color:var(--text-muted);">${c.created_at}</span></div>
            <div style="font-size: 0.9rem; margin-top:4px;">${c.content}</div>
          </div>
        `).join('');
      }

      // Store current task id for forms inside modal
      modalBackdrop.setAttribute('data-task-id', task.id);
      modalBackdrop.classList.add('show');
    });
}

function toggleChecklistItem(itemId) {
  fetch(`/tasks/api/checklist/${itemId}/toggle/`, {
    method: 'POST',
    headers: { 'X-CSRFToken': getCookie('csrftoken') }
  }).then(res => res.json()).then(data => showToast('Checklist updated', 'success'));
}

function postTaskComment() {
  const modalBackdrop = document.getElementById('taskModalBackdrop');
  const taskId = modalBackdrop.getAttribute('data-task-id');
  const input = document.getElementById('newCommentInput');
  const content = input.value.trim();

  if (!content) return;

  fetch(`/tasks/api/${taskId}/comment/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: `content=${encodeURIComponent(content)}`
  })
  .then(res => res.json())
  .then(data => {
    if (data.status === 'success') {
      input.value = '';
      openTaskModal(taskId);
      showToast('Comment posted', 'success');
    }
  });
}

function initQuickCreateTask() {
  const form = document.getElementById('quickTaskForm');
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const slug = form.getAttribute('data-project-slug');
      const formData = new FormData(form);

      fetch(`/tasks/api/project/${slug}/create/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCookie('csrftoken') },
        body: formData
      })
      .then(res => res.json())
      .then(data => {
        if (data.status === 'success') {
          showToast(`Task '${data.task.title}' created!`, 'success');
          location.reload();
        }
      });
    });
  }
}

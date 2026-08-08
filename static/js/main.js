/* TaskPulse Main JavaScript Engine */

document.addEventListener('DOMContentLoaded', () => {
  initThemeToggle();
  initSidebarToggle();
  initNotificationsDropdown();
  initCsrfToken();
});

// Get Cookie helper for CSRF Protection
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

// 1. Theme Toggle System
function initThemeToggle() {
  const themeToggleBtn = document.getElementById('themeToggleBtn');
  const themeIcon = document.getElementById('themeIcon');
  
  // Check local storage or dataset
  const savedTheme = localStorage.getItem('taskpulse_theme') || 'dark';
  document.documentElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
      const currentTheme = document.documentElement.getAttribute('data-theme');
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      
      document.documentElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('taskpulse_theme', newTheme);
      updateThemeIcon(newTheme);

      // Persist to user profile via API if logged in
      fetch('/accounts/toggle-theme/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'X-CSRFToken': getCookie('csrftoken')
        },
        body: `theme=${newTheme}`
      }).catch(err => console.log('Theme sync error:', err));
    });
  }
}

function updateThemeIcon(theme) {
  const themeIcon = document.getElementById('themeIcon');
  if (themeIcon) {
    themeIcon.className = theme === 'dark' ? 'ri-sun-line' : 'ri-moon-line';
  }
}

// 2. Sidebar Mobile Toggle
function initSidebarToggle() {
  const toggleSidebarBtn = document.getElementById('toggleSidebarBtn');
  const sidebar = document.querySelector('.sidebar');
  
  if (toggleSidebarBtn && sidebar) {
    toggleSidebarBtn.addEventListener('click', () => {
      sidebar.classList.toggle('show');
    });
  }
}

// 3. Notification Dropdown Toggle
function initNotificationsDropdown() {
  const notificationBtn = document.getElementById('notificationBtn');
  const notificationMenu = document.getElementById('notificationMenu');
  
  if (notificationBtn && notificationMenu) {
    notificationBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      notificationMenu.classList.toggle('show');
    });

    document.addEventListener('click', (e) => {
      if (!notificationMenu.contains(e.target) && !notificationBtn.contains(e.target)) {
        notificationMenu.classList.remove('show');
      }
    });
  }
}

// Global Toast Alert Helper
function showToast(message, type = 'info') {
  let toastContainer = document.getElementById('toastContainer');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'toastContainer';
    toastContainer.style.position = 'fixed';
    toastContainer.style.bottom = '24px';
    toastContainer.style.right = '24px';
    toastContainer.style.zIndex = '9999';
    toastContainer.style.display = 'flex';
    toastContainer.style.flexDirection = 'column';
    toastContainer.style.gap = '10px';
    document.body.appendChild(toastContainer);
  }

  const toast = document.createElement('div');
  toast.className = `glass-panel`;
  toast.style.padding = '14px 20px';
  toast.style.borderLeft = `4px solid ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#2563eb'}`;
  toast.style.fontSize = '0.9rem';
  toast.style.fontWeight = '500';
  toast.innerText = message;

  toastContainer.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transition = 'opacity 0.5s ease';
    setTimeout(() => toast.remove(), 500);
  }, 3500);
}

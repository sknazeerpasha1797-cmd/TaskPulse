/* TaskPulse Analytics Engine - Chart.js Integration */

document.addEventListener('DOMContentLoaded', () => {
  const analyticsCanvas = document.getElementById('statusChart');
  if (analyticsCanvas) {
    loadAnalyticsData('all');
  }
});

let statusChartInstance = null;
let trendChartInstance = null;
let teamChartInstance = null;
let priorityChartInstance = null;

function loadAnalyticsData(projectId) {
  fetch(`/analytics/api/data/?project_id=${projectId}`)
    .then(res => res.json())
    .then(data => {
      renderStatusChart(data.status);
      renderTrendChart(data.trend);
      renderTeamChart(data.team);
      renderPriorityChart(data.priority);
    });
}

function renderStatusChart(statusData) {
  const ctx = document.getElementById('statusChart').getContext('2d');
  if (statusChartInstance) statusChartInstance.destroy();

  statusChartInstance = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['To Do', 'In Progress', 'Review', 'Completed'],
      datasets: [{
        data: [statusData.TODO, statusData.IN_PROGRESS, statusData.REVIEW, statusData.COMPLETED],
        backgroundColor: ['#94a3b8', '#3b82f6', '#8b5cf6', '#10b981'],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#94a3b8' } }
      }
    }
  });
}

function renderTrendChart(trendData) {
  const ctx = document.getElementById('trendChart').getContext('2d');
  if (trendChartInstance) trendChartInstance.destroy();

  trendChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: trendData.labels,
      datasets: [
        {
          label: 'Tasks Created',
          data: trendData.created,
          borderColor: '#3b82f6',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          tension: 0.4,
          fill: true
        },
        {
          label: 'Tasks Completed',
          data: trendData.completed,
          borderColor: '#10b981',
          backgroundColor: 'rgba(16, 185, 129, 0.1)',
          tension: 0.4,
          fill: true
        }
      ]
    },
    options: {
      responsive: true,
      scales: {
        x: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } },
        y: { ticks: { color: '#94a3b8' }, grid: { color: 'rgba(255,255,255,0.05)' } }
      }
    }
  });
}

function renderTeamChart(teamData) {
  const ctx = document.getElementById('teamChart').getContext('2d');
  if (teamChartInstance) teamChartInstance.destroy();

  teamChartInstance = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: teamData.labels,
      datasets: [
        {
          label: 'Active Tasks',
          data: teamData.active,
          backgroundColor: '#3b82f6',
          borderRadius: 6
        },
        {
          label: 'Completed Tasks',
          data: teamData.completed,
          backgroundColor: '#10b981',
          borderRadius: 6
        }
      ]
    },
    options: {
      responsive: true,
      scales: {
        x: { ticks: { color: '#94a3b8' } },
        y: { ticks: { color: '#94a3b8' } }
      }
    }
  });
}

function renderPriorityChart(priorityData) {
  const ctx = document.getElementById('priorityChart').getContext('2d');
  if (priorityChartInstance) priorityChartInstance.destroy();

  priorityChartInstance = new Chart(ctx, {
    type: 'polarArea',
    data: {
      labels: ['Low', 'Medium', 'High'],
      datasets: [{
        data: [priorityData.LOW, priorityData.MEDIUM, priorityData.HIGH],
        backgroundColor: ['rgba(16, 185, 129, 0.7)', 'rgba(245, 158, 11, 0.7)', 'rgba(239, 68, 68, 0.7)']
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom', labels: { color: '#94a3b8' } }
      }
    }
  });
}

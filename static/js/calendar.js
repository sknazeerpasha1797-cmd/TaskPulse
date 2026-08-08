/* TaskPulse Interactive Calendar Engine */

document.addEventListener('DOMContentLoaded', () => {
  const calendarContainer = document.getElementById('calendarGridContainer');
  if (calendarContainer && window.calendarEvents) {
    renderMonthCalendar(new Date(), window.calendarEvents);
  }
});

function renderMonthCalendar(date, events) {
  const container = document.getElementById('calendarGridContainer');
  if (!container) return;

  const year = date.getFullYear();
  const month = date.getMonth();

  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const monthNames = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  
  const titleEl = document.getElementById('calendarMonthTitle');
  if (titleEl) titleEl.innerText = `${monthNames[month]} ${year}`;

  let html = `
    <div class="calendar-grid" style="display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px;">
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Sun</div>
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Mon</div>
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Tue</div>
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Wed</div>
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Thu</div>
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Fri</div>
      <div class="cal-header" style="font-weight:700; text-align:center; color:var(--text-muted); padding:10px;">Sat</div>
  `;

  // Empty leading days
  for (let i = 0; i < firstDay; i++) {
    html += `<div class="cal-day empty" style="min-height:90px; background:rgba(255,255,255,0.02); border-radius:8px;"></div>`;
  }

  // Days of current month
  for (let day = 1; day <= daysInMonth; day++) {
    const formattedDate = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    const dayEvents = events.filter(e => e.start === formattedDate);

    html += `
      <div class="cal-day glass-panel" style="min-height:100px; padding:8px; display:flex; flex-direction:column; gap:4px;">
        <span style="font-weight:600; font-size:0.85rem;">${day}</span>
        ${dayEvents.map(e => `
          <a href="${e.link}" class="tag ${e.priority === 'HIGH' ? 'priority-high' : 'priority-medium'}" style="text-decoration:none; font-size:0.7rem; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
            ${e.title}
          </a>
        `).join('')}
      </div>
    `;
  }

  html += `</div>`;
  container.innerHTML = html;
}

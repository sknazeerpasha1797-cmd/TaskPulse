# TaskPulse - Enterprise Project Management Platform

TaskPulse is a modern, full-stack Project Management application inspired by Trello and Asana. Built with Python (Django), Django REST Framework, Django Channels (WebSockets), HTML5, Vanilla CSS3 (Glassmorphism design), and JavaScript.

## Features

1. **Authentication & RBAC**
   - User Registration, Login, Logout, Profile Management, Avatar Uploads.
   - Project Role-Based Access Control (Owner, Admin, Member, Viewer).
   - Elevated User Admin Control Panel for system moderation.

2. **Dashboard & Analytics**
   - Metrics overview (Total Projects, Active Tasks, Completed Tasks, Upcoming Deadlines).
   - Team Activity Feed and Recent Notifications.
   - Interactive Chart.js graphs for productivity velocity, task completion rate, and workload distribution.

3. **Project & Task Management**
   - Create, Edit, Delete, Archive Projects.
   - Set deadlines, status (Planning, Active, Completed), owner, and team members.
   - Tasks with priorities (Low, Medium, High), labels, checklists, file attachments, rich descriptions, and due dates.

4. **Kanban Board**
   - Drag-and-drop workflow across columns: *To Do*, *In Progress*, *Review*, *Completed*.
   - Quick task adding and modal task detail editing.
   - Real-time WebSockets synchronization across concurrent user sessions.

5. **Team Collaboration & Real-Time Chat**
   - Invite users to projects with custom role assignments.
   - Live Project Chat room powered by WebSockets.
   - Task comments with `@username` mention detection and activity log tracking.

6. **Search & Multi-Filtering**
   - Instant search across tasks.
   - Filter by Priority, Project, Assigned User, and Due Date.

7. **Calendar View**
   - Interactive Monthly and Weekly calendar mapping tasks to due dates.

8. **Real-time Notifications**
   - Instant in-app WebSocket notification badge and inbox for assignments, completions, due date alerts, and mentions.

9. **Glassmorphism UI & Dark/Light Mode**
   - Responsive modern UI tailored for Desktop, Tablet, and Mobile.
   - Dark/Light mode toggle with `localStorage` state persistence.

---

## Technical Stack

- **Backend**: Django 5.0, Django REST Framework (DRF), Django Channels, Daphne
- **Database**: PostgreSQL (Ready with SQLite fallback for instant local run)
- **Real-Time**: WebSockets via Django Channels (`InMemoryChannelLayer` for zero-setup local dev)
- **Frontend**: HTML5, CSS3 (Glassmorphism & Flex/Grid layout system), JavaScript (Vanilla ES6+), Chart.js
- **Security**: CSRF protection, SQL injection prevention (ORM), XSS sanitization, Role-Based Access Control

---

## Setup & Running Locally

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Migration**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

3. **Populate Demo Data**
   ```bash
   python manage.py seed_demo_data
   ```

4. **Run Server (ASGI / Daphne)**
   ```bash
   python manage.py runserver 8000
   ```
   Or using Daphne directly:
   ```bash
   daphne -b 0.0.0.0 -p 8000 taskpulse.asgi:application
   ```

5. **Access Application**
   Open your browser at `http://127.0.0.1:8000`

   **Demo Accounts Created by `seed_demo_data`**:
   - **Admin**: `admin` / `password123`
   - **Manager**: `alex_manager` / `password123`
   - **Developer**: `sarah_dev` / `password123`
   - **Designer**: `mike_designer` / `password123`

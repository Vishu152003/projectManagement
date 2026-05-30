# ProjectTool (Django)

A student-focused project and task manager built with **Django**. Users can register/login, create projects, add tasks, track progress, and manage a profile (including skills and avatar uploads).

---

## Features

- **Student account**
  - Register and login (custom form)
  - Logout
  - Profile page with:
    - Avatar upload
    - Skills (stored as JSON)
    - Personal details + bio
    - Email notification preference

- **Projects & Tasks**
  - Create projects for the logged-in student
  - Create tasks inside a project
  - View project details with:
    - Total / completed / pending tasks
    - Completion percentage
  - Edit and delete projects/tasks
  - Toggle task completion (AJAX)

- **Dashboard analytics**
  - Completion percentage
  - Weekly task count
  - Monthly project count

- **Admin support**
  - Student admin page includes avatar preview

---

## Tech Stack

- **Backend:** Django
- **Templates:** Django templates
- **Frontend:** Bootstrap (CDN) + Font Awesome (CDN)
- **Storage:** SQLite (in this repo) + local media uploads

---

## Project Structure (high level)

- `projecttool/manage.py` — Django entry point
- `projecttool/projecttool/settings.py` — Django settings (DB, static/media, social auth)
- `projecttool/projects/models.py` — `Student`, `Project`, `Task` models
- `projecttool/projects/views.py` — request handlers (register/dashboard/profile/projects/tasks)
- `projecttool/projects/urls.py` — app routes
- `projecttool/template/project/` — HTML templates
- `projecttool/static/` — CSS/JS assets
- `projecttool/media/` — uploaded avatars

---

## Setup & Run

### 1) Install dependencies

```bash
pip install django pillow mysqlclient social-auth-app-django
```

> Note: `pillow` is required for `ImageField` (avatars).

### 2) Configure database

In `projecttool/projecttool/settings.py`, the database is configured for **MySQL**:

- `ENGINE`: `django.db.backends.mysql`
- `NAME`, `USER`, `PASSWORD`, `HOST`, `PORT`

If you want to use the included `db.sqlite3` instead, update `DATABASES` accordingly.

### 3) Social login (optional)

The project is configured with `social_django` and includes provider keys for:
- Google
- GitHub
- LinkedIn

For local testing, you can keep this as-is, or disable social routes if you don’t need it.

### 4) Run migrations

```bash
cd projecttool
python manage.py makemigrations
python manage.py migrate
```

### 5) Start the server

```bash
python manage.py runserver
```

Open:
- `http://127.0.0.1:8000/` (home/login)
- `http://127.0.0.1:8000/app/` (app routes)

---

## Media (Avatar Uploads)

Uploaded avatars are stored under:

- `projecttool/media/avatars/`

This repo also includes the required `MEDIA_URL` / `MEDIA_ROOT` settings, and the URL configuration serves media in `DEBUG` mode.

---

## Routes (main)

- `GET /` — app home
- `POST /app/login/` — register/login
- `/app/dashboard/` — dashboard
- `/app/projects/` — project list
- `/app/create-project/` — create project
- `/app/projects/<project_id>/` — project details
- `/app/task/create/<project_id>/` — create task
- `/app/task/edit/<task_id>/` — edit task
- `/app/task/<task_id>/toggle/` — toggle task completion (AJAX)
- `/app/profile/` — profile page
- `/app/logout/` — logout

---

## Notes / Known Considerations

- `Student.password` is stored as a plain `CharField` in `models.py` and is checked directly in `views.py`. This is fine for demo purposes, but not recommended for production. Use Django’s built-in authentication for real deployments.

- Social auth keys are present directly in `settings.py`. For production, move secrets to environment variables.

---

## License

Add your license text here (or leave blank if not applicable).

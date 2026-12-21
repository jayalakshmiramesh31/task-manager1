# TaskFlow: Task Management Web Application
Django, SQLite, Bootstrap 5 and JavaScript. Features: registration and login, per-user tasks, dashboard,
CRUD, search, status and due-date filters, sorting, completion tracking and validation.

## Setup in VS Code
1. Install Python 3.10+ (tick "Add Python to PATH") and VS Code with the Python extension.
2. Unzip, then use File > Open Folder > `taskmanager`.
3. Open Terminal > New Terminal and create a virtual environment:

       python -m venv venv
       venv\Scripts\activate          # Windows Command Prompt
       .\venv\Scripts\Activate.ps1    # Windows PowerShell
       source venv/bin/activate       # macOS / Linux

4. Install, create the database and run:

       pip install -r requirements.txt
       python manage.py makemigrations
       python manage.py migrate
       python manage.py runserver

5. Open http://127.0.0.1:8000/ and register. Press Ctrl+C to stop.

Optional: `python manage.py createsuperuser` (admin at /admin/), `python manage.py test` (tests).
If PowerShell blocks activation: `Set-ExecutionPolicy -Scope Process RemoteSigned`.
An internet connection is needed to load Bootstrap.

## Structure
- `project/` settings and main URLs
- `app/` models, views, urls, forms, tests, migrations
- `templates/` HTML pages
- `static/` CSS and JavaScript

## Upload to GitHub
Create an empty repository on GitHub, then:

    git init
    git add .
    git commit -m "Task management app"
    git branch -M main
    git remote add origin <your-repository-URL>
    git push -u origin main

## Before deploying online
Set `SECRET_KEY`, set `DEBUG=0`, update `ALLOWED_HOSTS` and configure static file hosting.

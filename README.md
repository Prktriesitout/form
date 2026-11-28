# Designation Joke Generator

A small web app that collects a name, email address, phone number, and job
designation, then generates a short joke using the OpenAI API. If the API is
unavailable or no API key is configured, the backend returns a built-in fallback
joke.

## Requirements

- Python 3.9 or newer
- An OpenAI API key (optional; fallback jokes work without one)

## Run locally on Windows

Open three PowerShell terminals from the project directory.

### 1. Set up the backend

```powershell
py -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if (-not (Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
```

Edit `backend\.env` and set `OPENAI_API_KEY` if you want AI-generated jokes.
Keep this file private; it is excluded from Git.

### 2. Start the API

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

The API is available at <http://127.0.0.1:8001>; interactive API docs are at
<http://127.0.0.1:8001/docs>.

### 3. Start the frontend

```powershell
Set-Location frontend
py -m http.server 5500 --bind 127.0.0.1
```

Open <http://127.0.0.1:5500>.

## Run tests

From the project directory:

```powershell
.\backend\.venv\Scripts\python.exe -m pytest backend\tests
```

## API endpoints

- `GET /` - API health message
- `POST /api/submit` - save submitted details and generate a joke
- `GET /api/users` - list saved submissions

The app stores submitted personal information and currently exposes the user
list without authentication. This is a local/demo configuration; add
authentication, restrict access to stored data, and configure production
origins and API URLs before deploying it publicly. Do not use real personal
information in a public demo.

## Configuration

Copy `backend/.env.example` to `backend/.env` and configure:

- `OPENAI_API_KEY` - optional OpenAI API key
- `OPENAI_MODEL` - model name (defaults to `gpt-4.1-mini`)
- `DATABASE_URL` - SQLAlchemy database URL (defaults to local SQLite)

## Push to GitHub

1. On GitHub, create a new empty repository. Do not initialize it with a README,
   license, or `.gitignore`.
2. From PowerShell, run these commands from the project directory. Replace the
   placeholders with your GitHub account and repository name.

```powershell
Set-Location D:\app\designation-joke-app

# Confirm local secrets and generated files are ignored before staging.
git check-ignore -v backend\.env backend\.venv backend\users.db
git status --short

# Stage and inspect the files that will be uploaded.
git add -A
git status --short
git diff --cached --name-only

# Create the first commit and set the default branch name.
git commit -m "Prepare designation joke app for GitHub"
git branch -M main

# Connect the new GitHub repository and push.
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git remote -v
git push -u origin main
```

If `origin` is already configured, use
`git remote set-url origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git`
instead of `git remote add origin`.

# Task Manager — Python Flask + PostgreSQL on Railway

A simple task management web application demonstrating PaaS deployment on Railway.

## Tech Stack
- **Backend:** Python 3, Flask
- **Database:** PostgreSQL (Railway managed)
- **ORM:** SQLAlchemy
- **Server:** Gunicorn
- **Platform:** Railway (PaaS)

## Features
- Create, read, update, and delete tasks (full CRUD)
- Mark tasks as done
- REST API (`/api/tasks`)
- Health check endpoint (`/health`)
- Environment variable-based configuration

---

## Local Development

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/taskmanager.git
cd taskmanager

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
cp .env.example .env
# Edit .env with your local database URL or leave it to use SQLite

# 5. Run
python app.py
# Visit http://localhost:5000
```

---

## Deploy to Railway

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/taskmanager.git
git push -u origin main
```

### Step 2 — Create Railway Project
1. Go to https://railway.app and log in
2. Click **New Project** → **Deploy from GitHub repo**
3. Select your `taskmanager` repository
4. Railway will detect Python and start building automatically

### Step 3 — Add PostgreSQL Database
1. Inside your Railway project, click **+ New** → **Database** → **Add PostgreSQL**
2. Railway provisions the database and automatically injects `DATABASE_URL` into your app's environment

### Step 4 — Add Environment Variables
In your Railway service → **Variables** tab, add:
```
SECRET_KEY=your-strong-random-secret-key
```
`DATABASE_URL` and `PORT` are injected by Railway automatically.

### Step 5 — Get Your URL
Go to your service → **Settings** → **Networking** → **Generate Domain**
Your app will be live at `https://your-app-name.up.railway.app`

---

## CI/CD
Every `git push` to `main` triggers an automatic redeploy on Railway.
No additional configuration needed — Railway watches the connected GitHub repository.

---

## API Endpoints

| Method | Endpoint           | Description        |
|--------|--------------------|--------------------|
| GET    | /api/tasks         | List all tasks     |
| POST   | /api/tasks         | Create a task      |
| GET    | /api/tasks/{id}    | Get one task       |
| PUT    | /api/tasks/{id}    | Update a task      |
| DELETE | /api/tasks/{id}    | Delete a task      |
| GET    | /health            | Health check       |

### Example POST body
```json
{
  "title": "Complete PaaS assignment",
  "description": "Deploy Flask app on Railway"
}
```

---

## Database Schema

```sql
CREATE TABLE tasks (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    description TEXT DEFAULT '',
    status      VARCHAR(20)  DEFAULT 'pending',
    created_at  TIMESTAMP    DEFAULT NOW(),
    updated_at  TIMESTAMP    DEFAULT NOW()
);
```

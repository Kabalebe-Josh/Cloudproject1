import os
from flask import Flask, request, jsonify, render_template_string
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Database configuration - reads from Railway environment variable
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
# Railway Postgres URLs use postgres:// but SQLAlchemy needs postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")

db = SQLAlchemy(app)


# ── Model ─────────────────────────────────────────────────────────────────────
class Task(db.Model):
    __tablename__ = "tasks"
    id         = db.Column(db.Integer, primary_key=True)
    title      = db.Column(db.String(200), nullable=False)
    description= db.Column(db.Text, default="")
    status     = db.Column(db.String(20), default="pending")   # pending | done
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id":          self.id,
            "title":       self.title,
            "description": self.description,
            "status":      self.status,
            "created_at":  self.created_at.isoformat(),
            "updated_at":  self.updated_at.isoformat(),
        }


# ── HTML UI ───────────────────────────────────────────────────────────────────
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Task Manager — PaaS Demo</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: Arial, sans-serif; background: #f0f2f5; color: #333; }
  header { background: #2E75B6; color: #fff; padding: 18px 32px; }
  header h1 { font-size: 22px; }
  header p  { font-size: 13px; opacity: .8; margin-top: 2px; }
  .container { max-width: 860px; margin: 32px auto; padding: 0 16px; }
  .card { background: #fff; border-radius: 8px; padding: 24px; margin-bottom: 24px;
          box-shadow: 0 1px 4px rgba(0,0,0,.1); }
  h2 { font-size: 16px; margin-bottom: 16px; color: #2E75B6; }
  input, textarea, select {
    width: 100%; padding: 9px 12px; margin-bottom: 10px;
    border: 1px solid #ccc; border-radius: 5px; font-size: 14px; }
  button { padding: 9px 20px; background: #2E75B6; color: #fff;
           border: none; border-radius: 5px; cursor: pointer; font-size: 14px; }
  button:hover { background: #1F5C99; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th { background: #f7f9fc; padding: 10px 12px; text-align: left;
       border-bottom: 2px solid #dde3ec; }
  td { padding: 10px 12px; border-bottom: 1px solid #eee; vertical-align: top; }
  .badge { display:inline-block; padding: 2px 10px; border-radius: 12px;
           font-size: 12px; font-weight: bold; }
  .pending { background: #fff3cd; color: #856404; }
  .done    { background: #d1e7dd; color: #0a3622; }
  .actions button { padding: 5px 12px; font-size: 12px; margin-right: 4px; }
  .del { background: #dc3545; }
  .del:hover { background: #b02a37; }
  .done-btn { background: #198754; }
  .done-btn:hover { background: #146c43; }
  #msg { padding: 10px 14px; border-radius: 5px; margin-bottom: 16px;
         display:none; font-size: 14px; }
  .success { background: #d1e7dd; color: #0a3622; }
  .error   { background: #f8d7da; color: #842029; }
</style>
</head>
<body>
<header>
  <h1>Task Manager</h1>
  <p>Python Flask + PostgreSQL deployed on Railway (PaaS Demo)</p>
</header>
<div class="container">

  <div id="msg"></div>

  <div class="card">
    <h2>Add New Task</h2>
    <input  id="title" placeholder="Task title *" />
    <textarea id="desc" rows="2" placeholder="Description (optional)"></textarea>
    <button onclick="createTask()">Add Task</button>
  </div>

  <div class="card">
    <h2>All Tasks</h2>
    <table>
      <thead>
        <tr><th>#</th><th>Title</th><th>Description</th><th>Status</th><th>Created</th><th>Actions</th></tr>
      </thead>
      <tbody id="taskTable"><tr><td colspan="6" style="color:#999">Loading...</td></tr></tbody>
    </table>
  </div>

</div>

<script>
  const show = (text, type) => {
    const m = document.getElementById('msg');
    m.textContent = text;
    m.className = type;
    m.style.display = 'block';
    setTimeout(() => m.style.display = 'none', 3000);
  };

  const loadTasks = async () => {
    const res = await fetch('/api/tasks');
    const data = await res.json();
    const tbody = document.getElementById('taskTable');
    if (!data.length) {
      tbody.innerHTML = '<tr><td colspan="6" style="color:#999">No tasks yet.</td></tr>';
      return;
    }
    tbody.innerHTML = data.map(t => `
      <tr>
        <td>${t.id}</td>
        <td><strong>${t.title}</strong></td>
        <td>${t.description || '—'}</td>
        <td><span class="badge ${t.status}">${t.status}</span></td>
        <td>${new Date(t.created_at).toLocaleString()}</td>
        <td class="actions">
          ${t.status === 'pending'
            ? `<button class="done-btn" onclick="markDone(${t.id})">Done</button>`
            : ''}
          <button class="del" onclick="deleteTask(${t.id})">Delete</button>
        </td>
      </tr>`).join('');
  };

  const createTask = async () => {
    const title = document.getElementById('title').value.trim();
    const desc  = document.getElementById('desc').value.trim();
    if (!title) { show('Title is required.', 'error'); return; }
    const res = await fetch('/api/tasks', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, description: desc })
    });
    if (res.ok) {
      document.getElementById('title').value = '';
      document.getElementById('desc').value  = '';
      show('Task added.', 'success');
      loadTasks();
    } else {
      show('Failed to add task.', 'error');
    }
  };

  const markDone = async (id) => {
    const res = await fetch(`/api/tasks/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: 'done' })
    });
    if (res.ok) { show('Task marked done.', 'success'); loadTasks(); }
  };

  const deleteTask = async (id) => {
    if (!confirm('Delete this task?')) return;
    const res = await fetch(`/api/tasks/${id}`, { method: 'DELETE' });
    if (res.ok) { show('Task deleted.', 'success'); loadTasks(); }
  };

  loadTasks();
</script>
</body>
</html>
"""


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


# CREATE
@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "title is required"}), 400
    task = Task(
        title=data["title"].strip(),
        description=data.get("description", "").strip(),
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


# READ ALL
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tasks])


# READ ONE
@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return jsonify(task.to_dict())


# UPDATE
@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    if "title" in data:
        task.title = data["title"].strip()
    if "description" in data:
        task.description = data["description"].strip()
    if "status" in data and data["status"] in ("pending", "done"):
        task.status = data["status"]
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(task.to_dict())


# DELETE
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "deleted"})


# ── Init & Run ────────────────────────────────────────────────────────────────
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

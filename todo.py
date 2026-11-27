from flask import Flask, render_template, url_for, request, redirect
from database import init_db, SessionLocal, Todo
from repositories import TodoRepository

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object("config")
init_db()

def get_session_repo():
    session = SessionLocal()
    repo = TodoRepository(session=session)
    return session, repo

@app.route("/", methods=["GET", "POST"])
def index():
    db_session, repo = get_session_repo()
    try:
        if request.method == "POST":
            task = request.form.get("content")
            importance = request.form.get("importance")
            repo.create_task(task, importance)
            return redirect(url_for("index"))
        else:
            tasks = repo.get_specific(Todo.id, Todo.content, Todo.importance,Todo.completed, Todo.created_at)
            return render_template('index.html', tasks=tasks)
    finally:
        db_session.close()

@app.route("/search", methods=["GET", "POST"])
def search():
    db_session, repo = get_session_repo()
    # term = (request.form.get("search") or "").strip()
    term = (request.args.get("q") or "").strip()
    try:
        tasks = repo.get_specific(
            Todo.id, Todo.content,Todo.importance ,Todo.completed, Todo.created_at, term=term or None
        )
        return render_template("index.html", tasks=tasks, term=term)
    finally:
        db_session.close()

@app.route("/delete/<int:task_id>", methods=["GET", "POST"])
def delete(task_id):
    db_session, repo = get_session_repo()
    try:
        task = repo.get_by_id(task_id)
        repo.delete_task(task)
        return redirect(url_for("index"))
    finally:
        db_session.close()

@app.route("/update/<int:task_id>", methods=["GET", "POST"])
def update(task_id):
    db_session, repo = get_session_repo()
    try:
        task = repo.get_by_id(task_id)
        if task is None:
            return "No task fount", 404

        if request.method == "POST":
            new_content = request.form.get("content_for_update")
            repo.update(task=task, content=new_content, importance=None, completed=None)
            return redirect(url_for("index"))

        return render_template("update.html", task=task)
    finally:
        db_session.close()

@app.post("/toggle/<int:task_id>")
def toggle_completed(task_id):
    db_session, repo = get_session_repo()
    try:
        task = repo.get_by_id(task_id)
        if task is None:
            return "Task not found", 404

        # completed = "done" in request.form
        completed = request.form.get("done")
        result = repo.update(task=task, content=None, importance=None, completed=bool(completed))
        if result is not None:
            return result
        return redirect(url_for("index"))
    except Exception:
        db_session.rollback()
    finally:
        db_session.close()

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
from flask import Flask, render_template, url_for, request, redirect, flash
from database import init_db, SessionLocal
from repositories import TodoRepository
from services import TodoService

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object("config")
init_db()


def get_session_repo():
    session = SessionLocal()
    repo = TodoRepository(session=session)
    serv = TodoService(repo=repo)
    return session, serv

@app.route("/", methods=["GET", "POST"])
def index():
    db_session, service = get_session_repo()
    try:
        if request.method == "POST":
            task = request.form.get("content")
            importance = request.form.get("importance")
            ok, result = service.create_task(task, importance)
            if not ok:
                flash(result, "error")
            else:
                flash("تمت إضافة المهمة بنجاح", "success")
            return redirect(url_for("index"))

        importance = request.args.get('importance', '')
        if importance in ('1', '2', '3', '4'):
            _, tasks = service.get_tasks(importance=importance)
            return render_template("index.html", tasks=tasks,  selected_importance=importance)
        else:
            _, tasks = service.get_tasks()
            return render_template("index.html", tasks=tasks)
        
    finally:
        db_session.close()


@app.route("/search", methods=["GET", "POST"])
def search():
    db_session, service = get_session_repo()
    term = (request.args.get("q") or "").strip()
    try:
        _, tasks = service.get_tasks(term=term or None)
        return render_template("index.html", tasks=tasks, term=term)
    finally:
        db_session.close()


@app.route("/delete/<int:task_id>", methods=["GET", "POST"])
def delete(task_id):
    db_session, service = get_session_repo()
    try:
        ok, err = service.delete_task(task_id)
        if not ok:
            flash(err, "error")
        return redirect(url_for("index"))
    finally:
        db_session.close()


@app.route("/update/<int:task_id>", methods=["GET", "POST"])
def update(task_id):
    db_session, service = get_session_repo()
    try:
        ok, task = service.get_task(task_id)
        if not ok or task is None:
            return "لا توجد مهمة لتحديثها", 404

        if request.method == "POST":
            new_content = request.form.get("content_for_update")
            new_importance = request.form.get("importance")
            updated_ok, err = service.update_task(
                task_id=task_id,
                content=new_content,
                importance=new_importance,
                completed=None,
            )
            if not updated_ok:
                flash(err, "error")
                return redirect(url_for("update", task_id=task_id))
            return redirect(url_for("index"))

        return render_template("update.html", task=task)
    finally:
        db_session.close()


@app.post("/toggle/<int:task_id>")
def toggle_completed(task_id):
    db_session, service = get_session_repo()
    try:
        ok, task = service.get_task(task_id)
        if not ok or task is None:
            return "لا توجد مهمة", 404

        completed = bool(request.form.get("done"))
        updated_ok, err = service.update_task(
            task_id=task_id,
            content=None,
            importance=None,
            completed=completed,
        )
        if not updated_ok:
            flash(err, "error")
        return redirect(url_for("index"))
    except Exception:
        db_session.rollback()
        return redirect(url_for("index"))
    finally:
        db_session.close()


if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
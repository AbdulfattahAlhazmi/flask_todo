from sqlalchemy import select
from database import Todo

class TodoRepository:
    def __init__(self, session):
        self.session = session

    def create_task(self, content, importance):
        task = Todo(content = content, importance=importance)
        self.session.add(task)
        try:
            self.session.commit()
            return task
        except Exception:
            self.session.rollback()
            return f"Error in inserting a new task!", 400
        
    def get_all(self):
        stmt = select(Todo).order_by(Todo.completed, Todo.importance, Todo.created_at.desc())
        return self.session.scalars(stmt).all()


    def get_specific(self, *columns, term: str | None = None):
        if not columns:
            return self.get_all()

        stmt = select(*columns).select_from(Todo)

        if term:
            stmt = stmt.where(Todo.content.ilike(f"%{term}%"))

        stmt = stmt.order_by(Todo.completed, Todo.importance,Todo.created_at.desc())
        return self.session.execute(stmt).all()

    def get_by_id(self, id):
        return self.session.get(Todo, id)


    def delete_task(self, id):
        try:
            self.session.delete(id)
            self.session.commit()
        except:
            self.session.rollback()
            return f"Error in deleting the task!", 400

    def update(self, task, *, content, importance, completed):
        if task is not None:
            if content is not None:
                task.content = content
            if importance is not None:
                task.importance = importance
            if completed is not None:
                task.completed = bool(completed)
            try:
                self.session.commit()
            except Exception as e:
                self.session.rollback()
                return f"Error {e}"
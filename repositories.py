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
            return True, task
        except Exception:
            self.session.rollback()
            return False, "خطأ في حفظ المهمة في قاعدة البيانات"
        
    def get_all(self):
        stmt = select(Todo).order_by(Todo.completed, Todo.importance, Todo.created_at.desc())
        tasks = self.session.scalars(stmt).all()
        return True, tasks


    def get_specific(self, *columns, term: str | None = None, importance: str | None = None):
        if not columns:
            return self.get_all()

        stmt = select(*columns).select_from(Todo)

        if term:
            stmt = stmt.where(Todo.content.ilike(f"%{term}%"))
        if importance:
            stmt = stmt.where(Todo.importance == int(importance))

        stmt = stmt.order_by(Todo.completed, Todo.importance,Todo.created_at.desc())
        tasks = self.session.execute(stmt).all()
        return True, tasks

    def get_by_id(self, id):
        task= self.session.get(Todo, id)
        return True, task


    def delete_task(self, id):
        try:
            self.session.delete(id)
            self.session.commit()
            return True, ""
        except:
            self.session.rollback()
            return False, "خطأ في حذف المهمة من قاعدة البيانات"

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
                return True, ""
            except Exception as e:
                self.session.rollback()
                return False, f"Error {e}"
class TodoService:
    def __init__(self, repo):
        self.repo = repo

    def clean_content(self, content):
        if not content:
            return ""
        return content.strip()

    def valid_content(self, content):
        cleaned = self.clean_content(content)
        if not cleaned:
            return False, "يجب إدخال مهمة"
        if len(cleaned) > 100:
            return False, "يجب أن تكون المهمة بين حرف واحد و 100 حرف"
        return True, cleaned

    def valid_importance(self, importance):
        if not importance:
            return False, "يجب تحديد الأهمية"
        if str(importance) not in ["1", "2", "3", "4"]:
            return False, "درجة الأهمية يجب أن تكون بين 1 و 4"
        return True, int(importance)

    def create_task(self, content, importance):
        ok, content_val = self.valid_content(content)
        if not ok:
            return False, content_val

        ok, importance_val = self.valid_importance(importance)
        if not ok:
            return False, importance_val

        return self.repo.create_task(content_val, importance_val)

    def get_tasks(self, term=None, importance=None):
        from database import Todo
        return self.repo.get_specific(
            Todo.id, Todo.content, Todo.importance, Todo.completed, Todo.created_at,
            term=term, importance=importance
        )

    def get_task(self, task_id):
        return self.repo.get_by_id(task_id)

    def delete_task(self, task_id):
        ok, task = self.repo.get_by_id(task_id)
        if not ok or task is None:
            return False, "المهمة غير موجودة"
        return self.repo.delete_task(task)

    def update_task(self, task_id, content=None, importance=None, completed=None):
        ok, task = self.repo.get_by_id(task_id)
        if not ok or task is None:
            return False, "المهمة غير موجودة"

        content_val = None
        if content is not None:
            ok, content_val = self.valid_content(content)
            if not ok:
                return False, content_val

        importance_val = None
        if importance is not None:
            ok, importance_val = self.valid_importance(importance)
            if not ok:
                return False, importance_val

        return self.repo.update(
            task=task,
            content=content_val,
            importance=importance_val,
            completed=completed,
        )
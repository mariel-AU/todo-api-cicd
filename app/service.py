"""Business logic only. This file knows nothing about HTTP or Flask."""


class ValidationError(Exception):
    """The data sent by the user is not valid."""


class TaskNotFound(Exception):
    """No task has the requested ID."""


def clean_title(title):
    if not isinstance(title, str) or not title.strip():
        raise ValidationError("title is required and must be text")
    title = title.strip()
    if len(title) > 100:
        raise ValidationError("title must be 100 characters or fewer")
    return title


class TaskService:
    """Keeps tasks in memory. They are cleared when the server restarts."""

    def __init__(self):
        self._tasks = {}
        self._next_id = 1

    def list_tasks(self):
        return list(self._tasks.values())

    def get(self, task_id):
        if task_id not in self._tasks:
            raise TaskNotFound(f"task {task_id} not found")
        return self._tasks[task_id]

    def create(self, title):
        task = {"id": self._next_id, "title": clean_title(title), "done": False}
        self._tasks[task["id"]] = task
        self._next_id += 1
        return task

    def update(self, task_id, changes):
        task = self.get(task_id)
        if "title" not in changes and "done" not in changes:
            raise ValidationError("send a title, done, or both")
        # Check everything first, so a bad request changes nothing.
        title = clean_title(changes["title"]) if "title" in changes else task["title"]
        done = changes.get("done", task["done"])
        if not isinstance(done, bool):
            raise ValidationError("done must be true or false")
        task.update(title=title, done=done)
        return task

    def delete(self, task_id):
        self.get(task_id)
        del self._tasks[task_id]

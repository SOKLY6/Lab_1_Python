from src.domain.task import Task


class TaskStorage:
    def __init__(self) -> None:
        self.tasks_list: list[Task] = []

    def add_tasks(self, new_tasks: list[Task]) -> None:
        self.tasks_list.extend(new_tasks)

    def get_list_tasks(self) -> list[Task]:
        return self.tasks_list

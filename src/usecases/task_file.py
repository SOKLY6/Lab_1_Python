import json
from typing import Iterable

from src.domain.task import Task


class FileSource:
    def __init__(self, filename: str) -> None:
        self.filename = filename

    def get_tasks(self) -> Iterable[Task]:
        with open(self.filename, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                data = json.loads(line)
                task = Task(id=int(data["id"]), payload=data["payload"])
                yield task

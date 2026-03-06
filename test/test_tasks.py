import json
from pathlib import Path

import pytest

from src.domain.task import Task, TaskSource
from src.repository.task_storage import TaskStorage
from src.usecases.task_api import TaskAPI
from src.usecases.task_file import FileSource
from src.usecases.task_generator import TaskGenerator
from src.usecases.task_interact import TaskInteract


@pytest.fixture
def sample_tasks():
    return [
        Task(id="1", payload="Исправить баг с гусем, который съел дедлайн"),
        Task(id="2", payload="Написать тесты для гусиного дозора"),
        Task(id="3", payload="Добавить функционал кормления гусей в прод")
    ]


@pytest.fixture
def tasks_file_path():
    return Path("source/tasks.jsonl")


@pytest.fixture
def tasks_from_file(tasks_file_path):
    file_source = FileSource(str(tasks_file_path))
    return list(file_source.get_tasks())


class TestTask:
    def test_task_creation(self):
        task = Task("1", "Исправить баг с гусем, который съел дедлайн")
        assert task.id == "1"
        assert task.payload == "Исправить баг с гусем, который съел дедлайн"
        assert task == Task("1", "Исправить баг с гусем, который съел дедлайн")
        assert task != Task("2", "Написать тесты для гусиного дозора")


class TestTaskSource:
    def test_classes_implement_protocol(self):
        assert issubclass(TaskGenerator, TaskSource)
        assert issubclass(FileSource, TaskSource)
        assert issubclass(TaskAPI, TaskSource)


class TestTaskGenerator:
    def test_generator_returns_tasks(self):
        generator = TaskGenerator(3)
        tasks = list(generator.get_tasks())
        assert len(tasks) == 3
        assert all(isinstance(t, Task) for t in tasks)
        assert tasks[0].id == 1
        assert tasks[1].id == 2
        assert tasks[2].id == 3


class TestFileSource:
    def test_file_source_reads_all_tasks(self, tasks_file_path):
        file_source = FileSource(str(tasks_file_path))
        tasks = list(file_source.get_tasks())
        
        assert len(tasks) == 10
        assert tasks[0].id == 1
        assert tasks[0].payload == "Исправить баг с гусем, который съел дедлайн"
        assert tasks[3].id == 4
        assert tasks[3].payload == "Починить гуся, украл ноутбук у разработчика"

    def test_file_source_returns_correct_task_ids(self, tasks_file_path):
        file_source = FileSource(str(tasks_file_path))
        tasks = list(file_source.get_tasks())
        
        expected_ids = [i for i in range(1, 11)]
        actual_ids = [task.id for task in tasks]
        assert actual_ids == expected_ids

    def test_file_source_returns_correct_payloads(self, tasks_file_path):
        file_source = FileSource(str(tasks_file_path))
        tasks = list(file_source.get_tasks())
        
        expected_payloads = [
            "Исправить баг с гусем, который съел дедлайн",
            "Написать тесты для гусиного дозора",
            "Добавить функционал кормления гусей в прод",
            "Починить гуся, украл ноутбук у разработчика",
            "Разблокировать вход в офис от стаи гусей",
            "Переписать говнокод, который написал гусь",
            "Освободить серверную от захвативших ее гусей",
            "Провести ревью кода, пока гусь не ущипнул",
            "Задеплоить фикс после гусиного переполоха",
            "Восстановить документацию, съеденную гусем"
        ]
        
        actual_payloads = [task.payload for task in tasks]
        assert actual_payloads == expected_payloads

    def test_file_source_file_not_found(self):
        file_source = FileSource("несуществующий_файл.jsonl")
        with pytest.raises(FileNotFoundError):
            list(file_source.get_tasks())


class TestTaskAPI:
    def test_api_returns_tasks(self):
        api = TaskAPI()
        tasks = list(api.get_tasks())
        assert len(tasks) == 3
        assert tasks[0].id == 100001
        assert tasks[0].payload == "Мяукнуть"


class TestTaskStorage:
    def test_storage_operations(self, sample_tasks):
        storage = TaskStorage()
        assert storage.get_list_tasks() == []
        
        storage.add_tasks(sample_tasks)
        assert len(storage.get_list_tasks()) == 3
        
        storage.add_tasks(sample_tasks[:2])
        assert len(storage.get_list_tasks()) == 5


class TestTaskInteract:
    def test_add_tasks_from_generator(self):
        task_interactor = TaskInteract()
        generator = TaskGenerator(3)
        count = task_interactor.add_tasks_from_source(generator)
        assert count == 3
        assert len(task_interactor.get_all_tasks()) == 3

    def test_add_tasks_from_file(self, tasks_file_path):
        task_interactor = TaskInteract()
        file_source = FileSource(str(tasks_file_path))
        count = task_interactor.add_tasks_from_source(file_source)
        assert count == 10
        assert len(task_interactor.get_all_tasks()) == 10

    def test_add_tasks_from_api(self):
        task_interactor = TaskInteract()
        api_source = TaskAPI()
        count = task_interactor.add_tasks_from_source(api_source)
        assert count == 3
        assert len(task_interactor.get_all_tasks()) == 3

    def test_add_tasks_multiple_sources(self, tasks_file_path):
        task_interactor = TaskInteract()
        task_interactor.add_tasks_from_source(TaskGenerator(2))
        task_interactor.add_tasks_from_source(FileSource(str(tasks_file_path)))
        task_interactor.add_tasks_from_source(TaskAPI())
        assert len(task_interactor.get_all_tasks()) == 15

    def test_invalid_source_raises_error(self):
        class NotASource:
            pass
        task_interactor = TaskInteract()
        with pytest.raises(TypeError):
            task_interactor.add_tasks_from_source(NotASource())


class TestIntegration:
    def test_full_flow(self, tasks_file_path):
        task_interactor = TaskInteract()
        task_interactor.add_tasks_from_source(FileSource(str(tasks_file_path)))
        task_interactor.add_tasks_from_source(TaskGenerator(2))
        task_interactor.add_tasks_from_source(TaskAPI())
        
        tasks = task_interactor.get_all_tasks()
        assert len(tasks) == 15
        
        payloads = [task.payload for task in tasks]
        
        assert "Исправить баг с гусем, который съел дедлайн" in payloads
        assert "Освободить серверную от захвативших ее гусей" in payloads
        assert any(p in TaskGenerator.TEXTS for p in payloads)
        assert "Мяукнуть" in payloads
"""Unit tests: check the business logic alone, without HTTP."""
import pytest

from app.service import TaskNotFound, TaskService, ValidationError


@pytest.fixture
def service():
    return TaskService()


def test_create_task(service):
    assert service.create("  Study  ") == {"id": 1, "title": "Study", "done": False}


def test_ids_are_not_reused(service):
    first = service.create("A")
    service.delete(first["id"])
    assert service.create("B")["id"] == 2


@pytest.mark.parametrize("title", [None, "", "   ", 123, "x" * 101])
def test_bad_titles_are_rejected(service, title):
    with pytest.raises(ValidationError):
        service.create(title)


def test_title_of_100_characters_is_allowed(service):
    assert len(service.create("x" * 100)["title"]) == 100


def test_mark_as_done(service):
    service.create("Study")
    assert service.update(1, {"done": True})["done"] is True


@pytest.mark.parametrize("changes", [{}, {"done": "yes"}, {"title": ""}])
def test_bad_updates_are_rejected(service, changes):
    service.create("Study")
    with pytest.raises(ValidationError):
        service.update(1, changes)


def test_failed_update_changes_nothing(service):
    service.create("Study")
    with pytest.raises(ValidationError):
        service.update(1, {"title": "New", "done": "yes"})
    assert service.get(1)["title"] == "Study"


def test_missing_task(service):
    with pytest.raises(TaskNotFound):
        service.get(99)
    with pytest.raises(TaskNotFound):
        service.delete(99)

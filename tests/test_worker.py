from app.main import create_app
from app.worker import run_once


def test_worker_executes_echo_task():
    app = create_app("sqlite://")
    with app.state.session_factory() as session:
        from app.models import Task

        task = Task(task_type="echo", payload={"message": "worker says hello"})
        session.add(task)
        session.commit()
        task_id = task.id

    outcome = run_once(app.state.session_factory)

    assert outcome["id"] == task_id
    assert outcome["status"] == "SUCCEEDED"
    assert outcome["result"] == {"message": "worker says hello"}
    assert outcome["attempts"] == 1

    with app.state.session_factory() as session:
        task = session.get(Task, task_id)
        assert task.status == "SUCCEEDED"
        assert task.completed_at is not None


def test_worker_marks_unsupported_task_failed():
    app = create_app("sqlite://")
    from app.models import Task

    with app.state.session_factory() as session:
        task = Task(task_type="not_allowed", payload={})
        session.add(task)
        session.commit()
        task_id = task.id

    outcome = run_once(app.state.session_factory)

    assert outcome["id"] == task_id
    assert outcome["status"] == "FAILED"
    assert "Unsupported task type" in outcome["error"]
    assert outcome["result"] is None


def test_worker_returns_none_when_queue_is_empty():
    app = create_app("sqlite://")
    assert run_once(app.state.session_factory) is None

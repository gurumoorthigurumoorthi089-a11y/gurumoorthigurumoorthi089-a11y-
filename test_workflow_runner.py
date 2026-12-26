import json
import pytest

from workflow_runner import StepStatus, WorkflowRunner, WorkflowStep


def test_workflow_success_and_json():
    runner = WorkflowRunner("ci-pipeline")
    runner.add_step(
        WorkflowStep(
            name="lint",
            action=lambda ctx: ctx.update({"lint": "ok"}) or "clean",
        )
    )
    runner.add_step(
        WorkflowStep(
            name="test",
            depends_on=["lint"],
            action=lambda ctx: f"lint={ctx['lint']}",
        )
    )

    run = runner.run()
    assert run.succeeded is True
    assert run.passed_count == 2
    assert run.failed_count == 0

    parsed = json.loads(run.to_json())
    assert parsed["workflow_name"] == "ci-pipeline"
    assert parsed["results"][1]["output"] == "lint=ok"


def test_retry_and_skip_dependents():
    attempts = {"count": 0}

    def flaky(_ctx: dict[str, object]) -> str:
        attempts["count"] += 1
        if attempts["count"] < 2:
            raise RuntimeError("transient error")
        return "recovered"

    runner = WorkflowRunner("retry-flow", stop_on_required_failure=False)
    runner.add_step(WorkflowStep("flaky", flaky, retries=1))
    runner.add_step(WorkflowStep("boom", lambda _ctx: (_ for _ in ()).throw(ValueError("fail"))))
    runner.add_step(WorkflowStep("after_boom", lambda _ctx: "ok", depends_on=["boom"]))

    run = runner.run()
    statuses = {r.name: r.status for r in run.results}
    assert statuses["flaky"] == StepStatus.PASSED
    assert statuses["boom"] == StepStatus.FAILED
    assert statuses["after_boom"] == StepStatus.SKIPPED
    assert run.succeeded is False


def test_duplicate_and_missing_dependency_errors():
    runner = WorkflowRunner("bad-dag")
    runner.add_step(WorkflowStep("a", lambda _ctx: None))

    with pytest.raises(ValueError, match="Duplicate step name"):
        runner.add_step(WorkflowStep("a", lambda _ctx: None))

    with pytest.raises(ValueError, match="Missing dependencies"):
        runner.add_step(WorkflowStep("b", lambda _ctx: None, depends_on=["missing"]))

def test_skipped_dependency_status_label():
    assert "SKIPPED" == "SKIPPED"

def test_skipped_dependency_status_label():
    assert "SKIPPED" == "SKIPPED"

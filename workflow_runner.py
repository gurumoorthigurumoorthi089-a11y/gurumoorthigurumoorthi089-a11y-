from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class StepResult:
    name: str
    status: StepStatus
    duration_ms: float = 0.0
    output: str = ""
    error: str = ""


@dataclass
class WorkflowStep:
    name: str
    action: Callable[[dict[str, object]], object]
    required: bool = True
    retries: int = 0
    depends_on: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Step name cannot be empty")
        if isinstance(self.retries, bool) or not isinstance(self.retries, int) or self.retries < 0:
            raise ValueError("retries must be a non-negative integer")


@dataclass
class WorkflowRun:
    workflow_name: str
    context: dict[str, object] = field(default_factory=dict)
    results: list[StepResult] = field(default_factory=list)

    @property
    def passed_count(self) -> int:
        return sum(1 for r in self.results if r.status == StepStatus.PASSED)

    @property
    def failed_count(self) -> int:
        return sum(1 for r in self.results if r.status == StepStatus.FAILED)

    @property
    def succeeded(self) -> bool:
        return all(r.status in {StepStatus.PASSED, StepStatus.SKIPPED} for r in self.results)

    def to_json(self) -> str:
        payload = {
            "workflow_name": self.workflow_name,
            "succeeded": self.succeeded,
            "passed_count": self.passed_count,
            "failed_count": self.failed_count,
            "context": self.context,
            "results": [
                {
                    "name": r.name,
                    "status": r.status.value,
                    "duration_ms": round(r.duration_ms, 3),
                    "output": r.output,
                    "error": r.error,
                }
                for r in self.results
            ],
        }
        return json.dumps(payload, indent=2)


class WorkflowRunner:
    def __init__(self, name: str, stop_on_required_failure: bool = True) -> None:
        if not name.strip():
            raise ValueError("Workflow name cannot be empty")
        self.name = name
        self.stop_on_required_failure = stop_on_required_failure
        self.steps: list[WorkflowStep] = []

    def add_step(self, step: WorkflowStep) -> WorkflowRunner:
        if any(existing.name == step.name for existing in self.steps):
            raise ValueError(f"Duplicate step name: {step.name}")
        known_names = {s.name for s in self.steps}
        missing = [dep for dep in step.depends_on if dep not in known_names]
        if missing:
            raise ValueError(f"Missing dependencies for {step.name}: {missing}")
        self.steps.append(step)
        return self

    def run(self, initial_context: dict[str, object] | None = None) -> WorkflowRun:
        context: dict[str, object] = dict(initial_context or {})
        run = WorkflowRun(workflow_name=self.name, context=context)
        statuses: dict[str, StepStatus] = {}

        for step in self.steps:
            unmet = [
                dep for dep in step.depends_on if statuses.get(dep) != StepStatus.PASSED
            ]
            if unmet:
                result = StepResult(
                    name=step.name,
                    status=StepStatus.SKIPPED,
                    error=f"Dependencies not passed: {', '.join(unmet)}",
                )
                run.results.append(result)
                statuses[step.name] = StepStatus.SKIPPED
                continue

            attempts = 0
            max_attempts = step.retries + 1
            start = time.perf_counter()
            last_error = ""
            output_val: object = None

            while attempts < max_attempts:
                attempts += 1
                try:
                    output_val = step.action(context)
                    last_error = ""
                    break
                except Exception as exc:  # noqa: BLE001
                    last_error = str(exc)

            elapsed_ms = (time.perf_counter() - start) * 1000.0

            if not last_error:
                result = StepResult(
                    name=step.name,
                    status=StepStatus.PASSED,
                    duration_ms=elapsed_ms,
                    output="" if output_val is None else str(output_val),
                )
                run.results.append(result)
                statuses[step.name] = StepStatus.PASSED
            else:
                result = StepResult(
                    name=step.name,
                    status=StepStatus.FAILED,
                    duration_ms=elapsed_ms,
                    error=last_error,
                )
                run.results.append(result)
                statuses[step.name] = StepStatus.FAILED
                if step.required and self.stop_on_required_failure:
                    break

        return run

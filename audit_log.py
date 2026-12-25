import json
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AuditEvent:
    action: str
    actor: str
    target: str
    details: dict[str, Any] = field(default_factory=dict)
    timestamp_s: float = field(default_factory=time.time)


class AuditLog:
    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def record(
        self,
        action: str,
        actor: str,
        target: str,
        details: dict[str, Any] | None = None,
    ) -> AuditEvent:
        if not action.strip() or not actor.strip() or not target.strip():
            raise ValueError("action, actor, and target must be non-empty")
        event = AuditEvent(
            action=action.strip(),
            actor=actor.strip(),
            target=target.strip(),
            details=dict(details or {}),
        )
        self._events.append(event)
        return event

    def filter_by_actor(self, actor: str) -> list[AuditEvent]:
        return [e for e in self._events if e.actor == actor]

    def to_jsonl(self) -> str:
        lines = [
            json.dumps(
                {
                    "action": e.action,
                    "actor": e.actor,
                    "target": e.target,
                    "details": e.details,
                    "timestamp_s": e.timestamp_s,
                },
                sort_keys=True,
                default=str,
            )
            for e in self._events
        ]
        return "\n".join(lines) + ("\n" if lines else "")

"""Structured context metadata attached to classes, methods, and functions for qa-healer."""

from contextvars import ContextVar
from functools import wraps
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

_ACTIVE_HEAL_CONTEXT: ContextVar[dict[str, str] | None] = ContextVar(
    "active_heal_context", default=None
)


def get_last_heal_context() -> dict[str, str] | None:
    """Return the most recently entered @heal_context metadata in this execution context."""
    return _ACTIVE_HEAL_CONTEXT.get()


def reset_last_heal_context() -> None:
    """Clear the active @heal_context before a new test starts."""
    _ACTIVE_HEAL_CONTEXT.set(None)


def heal_context(
    *,
    intent: str,
    module: str,
    locator_class: str = "",
    expected_state: str = "",
) -> Callable[[F], F]:
    """Attach machine-readable healing context to a Page Object class, method, or step function."""

    def decorator(obj: F) -> F:
        metadata = {
            "intent": intent,
            "module": module,
            "locator_class": locator_class,
            "expected_state": expected_state,
            "symbol": getattr(obj, "__qualname__", getattr(obj, "__name__", "")),
        }
        if isinstance(obj, type):
            obj.__heal_context__ = metadata  # type: ignore[attr-defined]
            return obj

        @wraps(obj)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            _ACTIVE_HEAL_CONTEXT.set(metadata)
            return obj(*args, **kwargs)

        wrapper.__heal_context__ = metadata  # type: ignore[attr-defined]
        return wrapper  # type: ignore[return-value]

    return decorator

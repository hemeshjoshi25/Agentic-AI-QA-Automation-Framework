"""Structured healing context attached to Page Object classes/methods for qa-healer.

Tracks the full call chain of @heal_context-decorated methods (e.g. LoginPage.load ->
BasePage.expect_visible) and freezes it at the moment of failure, so the healer sees the
business intent of the outer Page Object method, not just the generic inner helper.
"""

from contextvars import ContextVar
from functools import wraps
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

_CALL_STACK: ContextVar[tuple[dict[str, str], ...]] = ContextVar("heal_call_stack", default=())
_FAILURE_CHAIN: ContextVar[tuple[dict[str, str], ...] | None] = ContextVar(
    "heal_failure_chain", default=None
)
_LAST_LOCATOR_INTENT: ContextVar[dict[str, str] | None] = ContextVar(
    "last_locator_intent", default=None
)


def record_locator_intent(strategy: str, value: str, name: str, intent: str) -> None:
    """Record the active resolved LocatorSpec and its business intent before an action/assertion."""
    _LAST_LOCATOR_INTENT.set(
        {"strategy": strategy, "value": value, "name": name, "intent": intent}
    )


def get_last_heal_context() -> dict[str, Any] | None:
    """Return the healing context captured at the point of failure.

    `primary` is the outermost business-level (non-"common") method in the failing chain;
    `locator` is the exact resolved LocatorSpec + intent; `call_chain` lists every frame.
    """
    chain = _FAILURE_CHAIN.get()
    if not chain:
        return None
    business = [frame for frame in chain if frame.get("module") not in ("common", "navigation")]
    primary = business[0] if business else chain[0]
    return {
        **primary,
        "failing_helper": chain[-1].get("symbol", ""),
        "locator": _LAST_LOCATOR_INTENT.get(),
        "call_chain": list(chain),
    }


def reset_last_heal_context() -> None:
    """Clear captured healing context before a new test starts."""
    _CALL_STACK.set(())
    _FAILURE_CHAIN.set(None)
    _LAST_LOCATOR_INTENT.set(None)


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
            token = _CALL_STACK.set(_CALL_STACK.get() + (metadata,))
            try:
                return obj(*args, **kwargs)
            except Exception:
                # Freeze the deepest chain only once (innermost frame raises first).
                if _FAILURE_CHAIN.get() is None:
                    _FAILURE_CHAIN.set(_CALL_STACK.get())
                raise
            finally:
                _CALL_STACK.reset(token)

        wrapper.__heal_context__ = metadata  # type: ignore[attr-defined]
        return wrapper  # type: ignore[return-value]

    return decorator

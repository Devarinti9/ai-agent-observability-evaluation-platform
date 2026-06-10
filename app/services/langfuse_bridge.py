from contextlib import contextmanager
from typing import Any, Iterator
from app.config import settings

try:
    from langfuse import get_client
except ImportError:  # Optional dependency
    get_client = None


@contextmanager
def optional_langfuse_observation(name: str, input_data: dict[str, Any]) -> Iterator[Any | None]:
    """Create a Langfuse observation only when optional export is enabled."""
    if not settings.langfuse_enabled or get_client is None:
        yield None
        return

    client = get_client()
    with client.start_as_current_observation(as_type="span", name=name, input=input_data) as observation:
        yield observation

"""Low-overhead wall-clock diagnostics, independent of geometry gates."""
from contextlib import contextmanager
from contextvars import ContextVar
from time import perf_counter

_active = ContextVar("native_profile", default=None)


class ModelProfile:
    """One model's inclusive phase times and direct native RPC timings."""

    def __init__(self):
        self.phases = {}
        self.commands = {}

    @contextmanager
    def activate(self):
        token = _active.set(self)
        try:
            yield
        finally:
            _active.reset(token)

    @contextmanager
    def phase(self, name):
        with _timed(self.phases, name):
            yield

    def report(self):
        return {"phases": self.phases, "direct_rpc": self.commands}


@contextmanager
def phase(name):
    profile = _active.get()
    if profile is None:
        yield
    else:
        with profile.phase(name):
            yield


@contextmanager
def native_command(name, *, items=None):
    profile = _active.get()
    if profile is None:
        yield
    else:
        with _timed(profile.commands, name):
            if items is not None:
                row = profile.commands[name]
                row["items"] = row.get("items", 0) + items
            yield


@contextmanager
def _timed(rows, name):
    row = rows.setdefault(name, {"count": 0, "elapsed_seconds": 0.0, "failures": 0})
    started = perf_counter()
    row["count"] += 1
    try:
        yield
    except BaseException:
        row["failures"] += 1
        raise
    finally:
        row["elapsed_seconds"] += perf_counter() - started

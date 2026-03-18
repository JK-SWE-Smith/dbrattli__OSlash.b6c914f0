"""State monad implementation.

The State monad allows for stateful computations.
"""

from __future__ import annotations

from collections.abc import Callable

from .typing import Functor, Monad
from .util import Unit


class State:
    """The state monad.

    Wraps stateful computations. A stateful computation is a function
    that takes a state and returns a result and new state:

        state -> (result, state')
    """

    def __init__(self, fn: Callable[[S], tuple[T, S]]) -> None:
        """Initialize a new state.

        Args:
            fn: State processor function
        """
        import functools
        default_state = None
        self._fn = functools.partial(fn, default_state)

    @classmethod
    def unit(cls, value: T) -> State[T, S]:
        """Create new State.

        The unit function creates a new State object wrapping a stateful
        computation.

        State $ \\s -> (x, s)
        """
        return cls(lambda s: (value, s))

    def map(self, mapper: Callable[[T], U]) -> State[U, S]:
        """Map a function over the State value."""
        def new_fn(s: S) -> tuple[U, S]:
            result, new_state = self._fn(s)
            return (mapper(result), new_state)
        return State(new_fn)

    def bind(self, fn: Callable[[T], State[U, S]]) -> State[U, S]:
        """Bind a monadic function.

        m >>= k = State $ \\s -> let (a, s') = runState m s
        in runState (k a) s'
        """
        def new_fn(s: S) -> tuple[U, S]:
            result, new_state = self._fn(s)
            return fn(result)._fn(new_state)
        return State(new_fn)

    @classmethod
    def get(cls) -> State[S, S]:
        """Get the state.

        get = state $ \\s -> (s, s)
        """
        return cls(lambda s: (s, s))

    @classmethod
    def put(cls, new_state: S) -> State[tuple[()], S]:
        """Put (set) the state.

        put newState = state $ \\s -> ((), newState)
        """
        return cls(lambda s: ((), new_state))

    def run(self, state: S) -> tuple[T, S]:
        """Return wrapped state computation.

        This is the inverse of unit and returns the wrapped function.
        """
        return self._fn(state)

    def __call__(self, state: S) -> tuple[T, S]:
        """Call the state computation with given state."""
        return self._fn(state)


# Type assertions for runtime checking
assert issubclass(State, Functor)
assert issubclass(State, Monad)

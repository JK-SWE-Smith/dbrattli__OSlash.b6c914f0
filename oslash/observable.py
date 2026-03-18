"""The Observable Monad.

* https://www.youtube.com/watch?v=looJcaeboBY
* https://wiki.haskell.org/MonadCont_under_the_hood
* http://blog.sigfpe.com/2008/12/mother-of-all-monads.html
* http://www.haskellforall.com/2012/12/the-continuation-monad.html
"""

from __future__ import annotations

from collections.abc import Callable

from .typing import Functor, Monad
from .util import compose, identity


class Observable:
    """The Rx Observable Monad.

    The Rx Observable monad is based on the Continuation monad
    representing suspended computations in continuation-passing style
    (CPS).
    """

    def __init__(self, subscribe: Callable[[Callable[[T], None]], object]
        ) -> None:
        """Observable constructor.

        Args:
            subscribe: A callable that takes a callable (on_next)
        """
        self._subscribe = subscribe

    @classmethod
    def unit(cls, x: T) -> Observable[T]:
        """x -> Observable x"""
        def subscribe(on_next: Callable[[T], None]) -> object:
            on_next(x)
            return lambda: None
        return cls(subscribe)

    @classmethod
    def just(cls, x: T) -> Observable[T]:
        """Alias for unit."""
        return cls.unit(x)

    def map(self, mapper: Callable[[T], U]) -> Observable[U]:
        """Map a function over an observable.

        Haskell: fmap f m = Cont $ \c -> runCont m (c . f)
        """
        def subscribe(on_next: Callable[[U], None]) -> object:
            def transformed_next(value: T) -> None:
                on_next(mapper(value))
            return self._subscribe(transformed_next)
        return Observable(subscribe)

    def bind(self, fn: Callable[[T], Observable[U]]) -> Observable[U]:
        """Chain continuation passing functions.

        Haskell: m >>= k = Cont $ \c -> runCont m $ \a -> runCont (k a) c
        """
        def subscribe(on_next: Callable[[U], None]) -> object:
            def continuation(value: T) -> object:
                return fn(value)._subscribe(on_next)
            return self._subscribe(continuation)
        return Observable(subscribe)
    flat_map = bind

    def filter(self, predicate: Callable[[T], bool]) -> Observable[T]:
        """Filter the on_next continuation functions"""
        def subscribe(on_next: Callable[[T], None]) -> object:
            def filtered_next(value: T) -> None:
                if predicate(value):
                    on_next(value)
            return self._subscribe(filtered_next)
        return Observable(subscribe)

    @staticmethod
    def call_cc(fn: Callable[[Callable[[T2], Observable[U]]], Observable[T2]]
        ) -> Observable[T2]:
        """call-with-current-continuation.

        Haskell: callCC f = Cont $ \c -> runCont (f (\a -> Cont $ \_ -> c a )) c
        """
        def subscribe(on_next: Callable[[T2], None]) -> object:
            def kont(a: T2) -> Observable[U]:
                def inner_subscribe(obs_next: Callable[[U], None]) -> object:
                    on_next(a)
                    return lambda: None
                return Observable(inner_subscribe)
            return fn(kont)._subscribe(on_next)
        return Observable(subscribe)

    def subscribe(self, on_next: Callable[[T], None]) -> object:
        """Subscribe to the observable with an on_next callback."""
        return self._subscribe(on_next)

    def __or__(self, func: Callable[[T], Observable[U]]) -> Observable[U]:
        """Use | as operator for bind.

        Provide the | operator instead of the Haskell >>= operator
        """
        return self.bind(func)

    def __eq__(self, other: object) -> bool:
        """TODO: Implement this function"""
        if not isinstance(other, Observable):
            return False
        return self is other


# Type assertions for runtime checking
assert isinstance(Observable, Functor)
assert isinstance(Observable, Monad)

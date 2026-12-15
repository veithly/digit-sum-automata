"""Exact least-significant-first automata for sums of digit-restricted integers."""
from collections import deque
from itertools import product
from typing import Iterable


class DigitSumLanguage:
    """A fixed number of summands, sharing digit and residue restrictions.

    Numbers are padded with high zeroes. The ordinary digit set must include
    zero. The units column has a separate allowed set; exclude zero there
    if you want to rule out the zero summand. No primality test is implied.
    State space is exponential in the modulus and number of summands.
    """

    def __init__(self, *, base: int, count: int, digits: Iterable[int],
                 units: Iterable[int], modulus: int = 1,
                 residues: Iterable[int] | None = None):
        if base < 2 or count < 1 or modulus < 1:
            raise ValueError("base >= 2, count >= 1 and modulus >= 1 required")
        self.base, self.count, self.modulus = base, count, modulus
        self.digits, self.units = sorted(set(digits)), sorted(set(units))
        if (not self.digits or self.digits[0] != 0 or self.digits[-1] >= base
                or not self.units or not set(self.units) <= set(self.digits)):
            raise ValueError("digits must include zero, units must be a nonempty subset")
        self.residues = frozenset(range(modulus) if residues is None else residues)
        if not self.residues or any(not 0 <= r < modulus for r in self.residues):
            raise ValueError("invalid residue set")
        self._rows = self._group(self.digits)
        self._units = self._group(self.units)
        self._cache = {}

    def _group(self, choices):
        rows = [[] for _ in range(self.base)]
        for ds in product(choices, repeat=self.count):
            total = sum(ds)
            rows[total % self.base].append((total, ds))
        return rows

    def _start(self, digit):
        return self.base % self.modulus, frozenset(
            (total // self.base, tuple(sorted(v % self.modulus for v in ds)))
            for total, ds in self._units[digit]
        )

    def _step(self, state, digit):
        place, configs = state
        key = (state, digit)
        if key not in self._cache:
            self._cache[key] = (place * self.base % self.modulus, frozenset(
                ((total + carry) // self.base, tuple(sorted(
                    (r + place * x) % self.modulus for r, x in zip(rs, ds)
                )))
                for carry, rs in configs
                for total, ds in self._rows[(digit - carry) % self.base]
            ))
        return self._cache[key]

    def _accept(self, state):
        return any(carry == 0 and all(r in self.residues for r in rs)
                   for carry, rs in state[1])

    def accepts(self, target: int) -> bool:
        """Does the nonnegative target have an exact representation?"""
        if target < 0:
            return False
        target, digit = divmod(target, self.base)
        state = self._start(digit)
        while target:
            target, digit = divmod(target, self.base)
            state = self._step(state, digit)
        return self._accept(state)

    def witness(self, target: int) -> tuple[int, ...] | None:
        """Return an exact representation, or None if there is no witness."""
        if target < 0:
            return None
        target, digit = divmod(target, self.base)
        active = {}
        for total, ds in self._units[digit]:
            xs = tuple(sorted(ds, key=lambda v: (v % self.modulus, v)))
            active[(total // self.base, tuple(v % self.modulus for v in xs))] = xs
        place = self.base
        while target:
            target, digit = divmod(target, self.base)
            new = {}
            for (carry, _), xs in active.items():
                for total, ds in self._rows[(digit - carry) % self.base]:
                    ys = tuple(sorted((x + place * v for x, v in zip(xs, ds)),
                                      key=lambda y: (y % self.modulus, y)))
                    k = ((total + carry) // self.base, tuple(y % self.modulus for y in ys))
                    new.setdefault(k, ys)
            active = new
            place *= self.base
        return next((xs for (c, rs), xs in active.items()
                     if c == 0 and all(r in self.residues for r in rs)), None)

    def audit(self, *, target_units: Iterable[int], min_digits: int = 1):
        """Check all positive numbers in the chosen units classes, at least this long.

        Return (coverage_holds, counterexample_or_None, visited_states).
        A counterexample is reproducible but need not be the smallest.
        """
        target_units = sorted(set(target_units))
        if min_digits < 1 or any(not 0 <= d < self.base for d in target_units):
            raise ValueError("invalid length or target units")
        queue, seen = deque(), set()
        for u in target_units:
            state = self._start(u)
            if min_digits == 1 and u and not self._accept(state):
                return False, u, len(seen)
            if (state, 1) not in seen:
                seen.add((state, 1))
                queue.append((state, 1, u, self.base))
        while queue:
            state, length_cap, value, place = queue.popleft()
            length = min(min_digits, length_cap + 1)
            for d in range(self.base):
                nxt = self._step(state, d)
                number = value + d * place
                if d and length == min_digits and not self._accept(nxt):
                    return False, number, len(seen)
                k = (nxt, length)
                if k not in seen:
                    seen.add(k)
                    queue.append((nxt, length, number, place * self.base))
        return True, None, len(seen)

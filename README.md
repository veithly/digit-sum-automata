# Digit Sum Automata

An exact Python tool for sums of a fixed number of digit-restricted integers in any base, optionally with a residue condition on each summand. It can produce a representation of an individual target or certify a whole family of targets of unbounded length. It uses no third-party packages.

```python
from digit_sum_automata import DigitSumLanguage

language = DigitSumLanguage(base=5, count=3, digits=range(5), units={1, 2, 3})
assert language.audit(target_units=range(5), min_digits=2)[0]
values = language.witness(5**20 + 2)
assert values is not None and sum(values) == 5**20 + 2
```

- `accepts(n)` tests membership; `witness(n)` returns an exact tuple, or `None`.
- `audit(target_units=…, min_digits=…)` tests **every** positive integer of at least that many digits ending in one of the selected units digits. Its return value is `(holds, counterexample_or_None, visited_states)`. A counterexample need not be the smallest.
- `modulus=m, residues={…}` constrains every summand separately. This is an arithmetic filter, not a primality test.
- Ordinary permissible digits include zero because shorter summands are padded with high zeroes. A separate units restriction can forbid a zero summand.

The search reads the target from the units column upward. At each step a state stores the carry, the modular place value, and the distinct possible multisets of summand residues after that column. Equal residues permit permuting the identities of partial summands, which does not affect future choices. A positive final target digit, zero outgoing carry and permitted residues are the acceptance condition. The universal audit checks the finite reachable graph with the requested minimum target length capped in the state, rather than scanning to an arbitrary maximum integer. Large moduli or many summands can make the graph expensive.

Test with `python -m unittest -v`. The randomized tests compare both accepted targets and returned witnesses against an independent full Cartesian enumeration.

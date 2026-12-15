import itertools
import random
import unittest

from digit_sum_automata import DigitSumLanguage


def permitted(x, b, digits, units, m, residues):
    if x % m not in residues or x % b not in units:
        return False
    while x:
        x, d = divmod(x, b)
        if d not in digits:
            return False
    return True


class Tests(unittest.TestCase):
    def test_binary(self):
        L = DigitSumLanguage(base=2, count=2, digits={0, 1}, units={1})
        self.assertEqual(L.witness(2), (1, 1))
        self.assertTrue(L.audit(target_units={0}, min_digits=2)[0])
        good, counterexample, _ = L.audit(target_units={1})
        self.assertFalse(good)
        self.assertFalse(L.accepts(counterexample))

    def test_residue_counterexample(self):
        L = DigitSumLanguage(base=3, count=2, digits={0, 1, 2}, units={1},
                             modulus=2, residues={1})
        good, counterexample, _ = L.audit(target_units={1}, min_digits=3)
        self.assertFalse(good)
        self.assertGreaterEqual(counterexample, 3**2)
        self.assertEqual(counterexample % 3, 1)
        self.assertIsNone(L.witness(counterexample))

    def test_certified_large_membership(self):
        L = DigitSumLanguage(base=5, count=3, digits=range(5), units={1, 2, 3})
        self.assertTrue(L.audit(target_units=range(5), min_digits=2)[0])
        for n in [5, 6, 8, 5**65 - 1, 5**80, 5**90 + 2]:
            xs = L.witness(n)
            self.assertIsNotNone(xs)
            self.assertEqual(sum(xs), n)
            self.assertTrue(all(x % 5 in {1, 2, 3} for x in xs))

    def test_seeded_exhaustive(self):
        rng = random.Random(7261)
        for _ in range(72):
            b = rng.randrange(2, 7)
            k = rng.randrange(1, 4)
            m = rng.randrange(1, 5)
            ds = {0} | set(rng.sample(range(1, b), rng.randrange(b)))
            us = set(rng.sample(sorted(ds), rng.randrange(1, len(ds) + 1)))
            rs = set(rng.sample(range(m), rng.randrange(1, m + 1)))
            L = DigitSumLanguage(base=b, count=k, digits=ds, units=us,
                                 modulus=m, residues=rs)
            valid = [x for x in range(39) if permitted(x, b, ds, us, m, rs)]
            expected = {sum(t) for t in itertools.product(valid, repeat=k)}
            for n in range(39):
                witness = L.witness(n)
                self.assertEqual(L.accepts(n), n in expected)
                self.assertEqual(witness is not None, n in expected)
                if witness is not None:
                    self.assertEqual(sum(witness), n)
                    self.assertTrue(all(x in valid for x in witness))

    def test_empty_target_classes(self):
        L = DigitSumLanguage(base=2, count=1, digits={0}, units={0})
        self.assertTrue(L.audit(target_units=set())[0])
        self.assertTrue(L.accepts(0))
        self.assertFalse(L.accepts(-1))
        self.assertIsNone(L.witness(-1))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            DigitSumLanguage(base=2, count=1, digits={1}, units={1})


if __name__ == "__main__":
    unittest.main()

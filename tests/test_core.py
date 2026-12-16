import unittest

from split_bill.core import format_euros, parse_amount, split


class ParseAmountTests(unittest.TestCase):
    def test_comma_decimal(self):
        self.assertEqual(parse_amount("12,50"), 1250)

    def test_dot_single_decimal(self):
        self.assertEqual(parse_amount("12.5"), 1250)

    def test_integer(self):
        self.assertEqual(parse_amount("60"), 6000)

    def test_two_decimals_cents(self):
        self.assertEqual(parse_amount("0,05"), 5)

    def test_surrounding_whitespace(self):
        self.assertEqual(parse_amount(" 7,25 "), 725)

    def test_invalid_inputs(self):
        for text in ["", "abc", "-5", "12,345", "1.000,50", "12,", ",5", "1e3"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_amount(text)


class SplitTests(unittest.TestCase):
    def test_even_split(self):
        self.assertEqual(
            split(6000, ["Ana", "Luis", "Marta"]),
            {"Ana": 2000, "Luis": 2000, "Marta": 2000},
        )

    def test_remainder_goes_to_first_people(self):
        self.assertEqual(
            split(1000, ["Ana", "Luis", "Marta"]),
            {"Ana": 334, "Luis": 333, "Marta": 333},
        )

    def test_shares_sum_to_total(self):
        for total in [0, 1, 99, 1001, 123457]:
            with self.subTest(total=total):
                self.assertEqual(sum(split(total, ["a", "b", "c", "d"]).values()), total)

    def test_single_person(self):
        self.assertEqual(split(1250, ["Ana"]), {"Ana": 1250})

    def test_preserves_order(self):
        self.assertEqual(list(split(100, ["Zoe", "Ana"])), ["Zoe", "Ana"])

    def test_no_people(self):
        with self.assertRaises(ValueError):
            split(100, [])

    def test_duplicate_names(self):
        with self.assertRaises(ValueError):
            split(100, ["Ana", "Ana"])

    def test_negative_total(self):
        with self.assertRaises(ValueError):
            split(-1, ["Ana"])


class FormatEurosTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(format_euros(1250), "12,50 €")

    def test_zero(self):
        self.assertEqual(format_euros(0), "0,00 €")

    def test_small(self):
        self.assertEqual(format_euros(5), "0,05 €")

    def test_negative(self):
        self.assertEqual(format_euros(-150), "-1,50 €")


if __name__ == "__main__":
    unittest.main()

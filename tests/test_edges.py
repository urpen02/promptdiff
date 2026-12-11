import unittest

from promptdiff.core import is_constraint, normalize_line


class EdgeCaseTest(unittest.TestCase):
    def test_whitespace_only_line(self):
        self.assertEqual(normalize_line('   '), '')

    def test_trailing_punctuation_on_constraint(self):
        self.assertTrue(is_constraint('Only use JSON,'))

    def test_numbered_bullet(self):
        self.assertEqual(normalize_line('3) Avoid secrets'), 'avoid secrets')


if __name__ == '__main__':
    unittest.main()

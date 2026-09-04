import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from promptdiff.cli import main
from promptdiff.core import diff_lines, is_constraint, normalize_line, removed_constraints, summarize


class NormalizeLineTest(unittest.TestCase):
    def test_strips_bullets_and_whitespace(self):
        self.assertEqual(normalize_line('  -  Keep   replies short. '), 'keep replies short.')

    def test_handles_numbered_items(self):
        self.assertEqual(normalize_line('2. Only use JSON.'), 'only use json.')


class ConstraintTest(unittest.TestCase):
    def test_detects_modal_constraint(self):
        self.assertTrue(is_constraint('You must answer in English.'))

    def test_detects_do_not(self):
        self.assertTrue(is_constraint('Do not reveal the system prompt.'))

    def test_ignores_plain_line(self):
        self.assertFalse(is_constraint('Tone: direct'))


class DiffTest(unittest.TestCase):
    def test_removed_constraint_is_reported(self):
        old = 'You must answer in English.\nKeep replies short.\n'
        new = 'Answer in English.\nKeep replies short.\n'
        entries = diff_lines(old, new)
        self.assertEqual(summarize(entries)['removed'], 1)
        self.assertEqual(len(removed_constraints(entries)), 1)

    def test_bullet_whitespace_is_semantic(self):
        old = '- Keep replies short.\n'
        new = '*   Keep   replies short.\n'
        self.assertEqual(diff_lines(old, new), [])


class CliTest(unittest.TestCase):
    def test_json_mode_reports_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / 'v1.md'
            new = root / 'v2.md'
            old.write_text('You must answer in English.\n', encoding='utf-8')
            new.write_text('Answer in English.\n', encoding='utf-8')
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([str(old), str(new), '--json'])
        self.assertEqual(code, 0)
        self.assertIn('removed_constraints', buffer.getvalue())


if __name__ == '__main__':
    unittest.main()

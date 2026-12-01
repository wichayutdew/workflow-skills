from pathlib import Path
import tempfile
import unittest

from validate_workflow_links import check


class WorkflowLinksTests(unittest.TestCase):
    def test_links_are_local_complete_and_independent_of_cwd(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'skill'
            root.mkdir()
            (root / 'SKILL.md').write_text('[guide](guide.md)\n[web](https://example.org/missing)\n[anchor](#local)\n```text\n[example](absent.md)\n```\n')
            (root / 'guide.md').write_text('Guide')
            self.assertEqual(check(root), ([], 1))
            (root / 'guide.md').unlink()
            self.assertIn('missing link target', check(root)[0][0])
            (root / 'SKILL.md').write_text('[sibling](../other/SKILL.md)')
            self.assertIn('escapes standalone skill', check(root)[0][0])

    def test_shared_helpers_have_identical_contracts(self):
        root = Path(__file__).resolve().parents[1] / 'skills'
        groups = {
            'task_context.py': ('work', 'mr-review', 'mr-comment', 'investigate', 'breakdown'),
            'host_cli.py': ('work', 'mr-review', 'mr-comment', 'investigate'),
            'review_snapshot.py': ('mr-review', 'mr-comment'),
            'ci-wait.sh': ('work', 'mr-comment'),
            'update-managed-region.sh': ('work', 'mr-comment'),
        }
        for filename, names in groups.items():
            with self.subTest(filename=filename):
                copies = [(root / name / 'scripts' / filename).read_bytes() for name in names]
                self.assertTrue(all(value == copies[0] for value in copies))


if __name__ == '__main__':
    unittest.main()

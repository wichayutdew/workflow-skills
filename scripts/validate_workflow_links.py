import argparse
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


NAMES = ('work', 'mr-review', 'mr-comment', 'investigate', 'breakdown', 'iterative-improvement', 'dashboard-creator')


def check(root):
    failures, count = [], 0
    for path in sorted(root.rglob('*.md')):
        text = re.sub(r'(?ms)^```.*?^```[^\n]*$', '', path.read_text())
        for match in re.finditer(r'\[[^\]\n]*\]\(([^)\n]+)\)', text):
            target = match.group(1).strip().split(' ', 1)[0].strip('<>')
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path or target.startswith('/'):
                continue
            resolved = (path.parent / unquote(parsed.path)).resolve()
            if not resolved.is_relative_to(root.resolve()):
                failures.append(f'{path}: link escapes standalone skill: {target}')
            elif not resolved.exists():
                failures.append(f'{path}: missing link target: {target}')
            count += 1
    return failures, count


def main():
    parser = argparse.ArgumentParser(description='Check local Markdown links in standalone workflow packages.')
    parser.add_argument('roots', nargs='*', type=Path)
    args = parser.parse_args()
    roots = args.roots or [Path(__file__).resolve().parents[1] / 'skills' / name for name in NAMES]
    failures, total = [], 0
    for root in roots:
        if not (root / 'SKILL.md').is_file():
            failures.append(f'{root}: missing SKILL.md')
            continue
        errors, count = check(root)
        failures.extend(errors)
        total += count
    for failure in failures:
        print(failure, file=sys.stderr)
    print(f'Checked {total} local links across {len(roots)} workflow packages.')
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())

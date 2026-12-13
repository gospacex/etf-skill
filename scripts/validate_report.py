#!/usr/bin/env python3
"""Pre-delivery validation for a report HTML: inline JS syntax + DOM id refs.

Usage:
    python3 validate_report.py <report.html> [--node-check]

Checks:
  1. Every inline <script> is extracted and passed to `node --check`.
  2. Every getElementById('x') target exists as an id="x" in the HTML.
  3. No external CDN <script src> remains (ECharts must be inlined).
  4. The mandatory disclaimer text is present.

Exit code 0 only when all checks pass.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

DISCLAIMER = '以上内容基于公开数据和量化分析，仅供参考，不构成投资建议。'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('report', help='Path to the report HTML')
    ap.add_argument('--no-node', action='store_true', help='Skip node --check')
    args = ap.parse_args()

    if not os.path.exists(args.report):
        sys.exit('report not found: ' + args.report)
    html = open(args.report, encoding='utf-8').read()
    errors = []

    # 1) inline JS syntax
    blocks = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', html, re.S)
    if not blocks:
        errors.append('no inline <script> found')
    if not args.no_node:
        for i, b in enumerate(blocks):
            with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f:
                f.write(b)
                path = f.name
            try:
                r = subprocess.run(['node', '--check', path], capture_output=True, text=True)
                if r.returncode != 0:
                    errors.append('JS syntax error in block %d: %s' % (i, r.stderr.strip()[:300]))
            finally:
                os.unlink(path)

    # 2) DOM id references
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    refs = set(re.findall(r"getElementById\('([^']+)'\)", html))
    missing = sorted(refs - ids)
    if missing:
        errors.append('getElementById targets missing: ' + ', '.join(missing))

    # 3) external CDN scripts
    ext = re.findall(r'<script[^>]*\bsrc="(https?://[^"]+)"', html)
    if ext:
        errors.append('external script src found (inline required): ' + ', '.join(ext))

    # 4) disclaimer
    if DISCLAIMER not in html:
        errors.append('mandatory disclaimer missing')

    print('inline script blocks:', len(blocks))
    print('DOM ids defined:', len(ids), 'refs:', len(refs))
    if errors:
        print('VALIDATION FAILED:')
        for e in errors:
            print(' -', e)
        sys.exit(1)
    print('VALIDATION OK')


if __name__ == '__main__':
    main()

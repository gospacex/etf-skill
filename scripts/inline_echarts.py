#!/usr/bin/env python3
"""Inject the bundled ECharts library into a report HTML skeleton.

Usage:
    python3 inline_echarts.py <report.html> [--asset /path/to/echarts.min.js]

Replaces the marker ``<!-- ECHARTS_INLINE -->`` with an inline <script> block.
Inlining avoids preview environments where external CDNs are unreachable.
"""
import argparse
import os
import sys

DEFAULT_ASSET = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'assets', 'echarts.min.js'
)
MARKER = '<!-- ECHARTS_INLINE -->'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('report', help='Path to the report HTML file')
    ap.add_argument('--asset', default=DEFAULT_ASSET, help='Path to echarts.min.js')
    args = ap.parse_args()

    if not os.path.exists(args.report):
        sys.exit('report not found: ' + args.report)
    if not os.path.exists(args.asset):
        sys.exit('echarts asset not found: ' + args.asset)

    html = open(args.report, encoding='utf-8').read()
    if MARKER not in html:
        sys.exit('marker not found in report (already inlined?): ' + MARKER)

    lib = open(args.asset, encoding='utf-8').read()
    # 防止库内容里出现 </script> 提前闭合脚本标签
    lib = lib.replace('</script>', '<\\/script>')
    block = '<script>/* ECharts 5 内联，避免预览环境 CDN 不可达 */\n' + lib + '\n</script>'
    html = html.replace(MARKER, block, 1)
    open(args.report, 'w', encoding='utf-8').write(html)
    print('injected ECharts into', args.report, 'html bytes:', len(html.encode()))


if __name__ == '__main__':
    main()

from __future__ import annotations
import argparse, json, sys
from .scanner import scan_path
from . import __version__

def _print_human(result):
    print(f"FALSEWORK Open-Core v{__version__}")
    print(f"Scanned: {result.root}")
    print(f"Files scanned: {result.files_scanned}")
    print(f"Findings: {len(result.findings)}")
    for f in result.findings:
        print(f"- [{f.severity}/{f.confidence}] {f.rule_id} {f.file}:{f.line}:{f.column} {f.title}")
        print(f"  evidence: {f.evidence}")
        print(f"  why: {f.explanation}")
        print(f"  fix: {f.remediation}")
    if result.errors:
        print(f"Errors: {len(result.errors)}")
        for e in result.errors:
            print(f"- {e['file']}: {e['error']}")

def cmd_scan(args):
    try:
        result = scan_path(args.path, excludes=args.exclude or [], max_bytes=args.max_bytes)
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if args.format == 'json':
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        _print_human(result)
    if result.errors and args.fail_on_error:
        return 2
    return 1 if result.findings else 0

def build_parser():
    p = argparse.ArgumentParser(prog='falsework', description='FALSEWORK Open-Core: scan source code for suspicious/misleading tests.')
    p.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('scan', help='Scan a file or directory')
    s.add_argument('path', help='File or directory to scan')
    s.add_argument('--format', choices=['text','json'], default='text')
    s.add_argument('--exclude', action='append', default=[], help='Directory/file name to exclude (repeatable)')
    s.add_argument('--max-bytes', type=int, default=1_000_000, help='Max file size to scan (default 1000000)')
    s.add_argument('--fail-on-error', action='store_true', help='Exit 2 if files could not be scanned')
    s.set_defaults(func=cmd_scan)
    return p

def main(argv=None):
    p = build_parser()
    args = p.parse_args(argv)
    return args.func(args)

if __name__ == '__main__':
    raise SystemExit(main())

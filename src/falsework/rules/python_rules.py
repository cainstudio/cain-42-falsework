from __future__ import annotations
import ast
from typing import List
from ..models import Finding

def _src_line(source: str, lineno: int) -> str:
    lines = source.splitlines()
    if 1 <= lineno <= len(lines):
        return lines[lineno-1].strip()[:200]
    return ""

def _is_assert_true(node: ast.AST) -> bool:
    if isinstance(node, ast.Assert):
        t = node.test
        if isinstance(t, ast.Constant) and t.value is True:
            return True
        # 1 == 1, "x" == "x"
        if isinstance(t, ast.Compare) and len(t.ops)==1 and len(t.comparators)==1:
            if isinstance(t.ops[0], ast.Eq):
                l, r = t.left, t.comparators[0]
                if isinstance(l, ast.Constant) and isinstance(r, ast.Constant) and l.value == r.value:
                    return True
                if isinstance(l, ast.Name) and isinstance(r, ast.Name) and l.id == r.id:
                    return True
        return False
    return False

def _has_assert_or_raises(body: list[ast.stmt]) -> bool:
    for node in ast.walk(ast.Module(body=body, type_ignores=[])):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call):
            # pytest.raises / self.assertRaises
            func = node.func
            name = None
            if isinstance(func, ast.Attribute): name = func.attr
            if isinstance(func, ast.Name): name = func.id
            if name and ('raises' in name.lower() or name.startswith('assert')):
                return True
        if isinstance(node, ast.Raise):
            # bare raise in except is not a test assertion; but raise is uncommon
            pass
        if isinstance(node, ast.With):
            for item in node.items:
                ctx = item.context_expr
                if isinstance(ctx, ast.Call):
                    func = ctx.func
                    name = func.attr if isinstance(func, ast.Attribute) else (func.id if isinstance(func, ast.Name) else None)
                    if name and 'raises' in name.lower():
                        return True
    return False

def _calls_name(node: ast.AST, names: set[str]) -> bool:
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f=n.func
            if isinstance(f, ast.Name) and f.id in names: return True
            if isinstance(f, ast.Attribute) and f.attr in names: return True
    return False

def check_file(path: str, source: str) -> List[Finding]:
    findings: List[Finding] = []
    try:
        tree = ast.parse(source, filename=path)
    except SyntaxError:
        return findings

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        name = node.name
        is_test = name.startswith('test_') or name.startswith('test') or name.endswith('_test')
        # only inspect test-like functions
        if not is_test:
            continue
        body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))] # skip docstring
        if not body:
            findings.append(Finding(
                rule_id='FW001', title='Empty or pass-only test', severity='high', confidence='high',
                file=path, line=node.lineno, column=node.col_offset, evidence=_src_line(source,node.lineno),
                explanation='Test function has no body statements after docstring, so it cannot verify behavior.',
                remediation='Add meaningful assertions that exercise and verify the claimed behavior.'
            , kind='confirmed'))
            continue

        # FW001 unconditional pass
        if len(body)==1 and isinstance(body[0], ast.Pass):
            findings.append(Finding(
                rule_id='FW001', title='Unconditional pass test', severity='high', confidence='high',
                file=path, line=body[0].lineno, column=body[0].col_offset, evidence=_src_line(source,body[0].lineno),
                explanation='Test contains only `pass`, so it always succeeds without verifying behavior.',
                remediation='Replace pass with real setup, execution, and assertions.', kind='confirmed'))
            continue
        if len(body)==1 and isinstance(body[0], ast.Return) and body[0].value is None:
            findings.append(Finding(
                rule_id='FW001', title='Return-only test', severity='high', confidence='high',
                file=path, line=body[0].lineno, column=body[0].col_offset, evidence=_src_line(source,body[0].lineno),
                explanation='Test returns immediately and performs no assertions.',
                remediation='Exercise the code under test and assert on its behavior.', kind='confirmed'))
            continue
        if len(body)==1 and _is_assert_true(body[0]):
            findings.append(Finding(
                rule_id='FW002', title='Tautological assertion', severity='high', confidence='high',
                file=path, line=body[0].lineno, column=body[0].col_offset, evidence=_src_line(source,body[0].lineno),
                explanation='Assertion is tautological and cannot fail (e.g. assert True or constant equality).',
                remediation='Assert on the actual output/side effect of the code under test.', kind='confirmed'))
            continue

        # FW002 any tautological assert
        for n in ast.walk(node):
            if _is_assert_true(n):
                findings.append(Finding(
                    rule_id='FW002', title='Tautological assertion', severity='high', confidence='high',
                    file=path, line=n.lineno, column=getattr(n,'col_offset',0), evidence=_src_line(source,n.lineno),
                    explanation='Assertion is tautological and cannot fail.',
                    remediation='Replace with an assertion derived from the code under test.', kind='confirmed'))
                break

        # FW003 no assertions / no raises
        if not _has_assert_or_raises(body):
            findings.append(Finding(
                rule_id='FW003', title='Assertion-free test', severity='medium', confidence='medium',
                file=path, line=node.lineno, column=node.col_offset, evidence=_src_line(source,node.lineno),
                explanation='Test function contains no assert/raises/expected-exception checks (heuristic). It may execute code but does not verify outcomes.',
                remediation='Add explicit assertions about returned values or side effects.', kind='heuristic'))

        # FW004 mock-only verification (heuristic): assigns Mock and only asserts mock.called / mock.return_value
        has_mock = False
        mock_names = set()
        for n in ast.walk(node):
            if isinstance(n, ast.Assign):
                if isinstance(n.value, ast.Call):
                    fname = n.value.func
                    fname_s = fname.id if isinstance(fname, ast.Name) else (fname.attr if isinstance(fname, ast.Attribute) else '')
                    if fname_s in ('Mock','MagicMock','AsyncMock'):
                        has_mock=True
                        for t in n.targets:
                            if isinstance(t, ast.Name): mock_names.add(t.id)
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in mock_names:
                pass
        if has_mock and mock_names:
            # suspicious: asserts only reference mock objects / return_value and no call to non-mock function other than mock setup
            asserts = [n for n in ast.walk(node) if isinstance(n, ast.Assert)]
            if asserts:
                mock_only = True
                for a in asserts:
                    uses_mock=False
                    for n in ast.walk(a.test):
                        if isinstance(n, ast.Name) and n.id in mock_names: uses_mock=True
                        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in mock_names: uses_mock=True
                    # also detect assert mock.return_value == X
                    if not uses_mock:
                        mock_only=False; break
                if mock_only:
                    findings.append(Finding(
                        rule_id='FW004', title='Mock-only assertion', severity='medium', confidence='medium',
                        file=path, line=asserts[0].lineno, column=asserts[0].col_offset, evidence=_src_line(source,asserts[0].lineno),
                        explanation='Assertions only reference mock objects/return values (heuristic). This may verify mock configuration rather than real behavior.',
                        remediation='Assert on the real system under test output; use mocks only for dependencies.', kind='heuristic'))

        # FW005 constant-vs-constant comparison in assert (beyond tautology): assert 200 == 200-like patterns already caught; also assert result == "ok" when result assigned to literal
        for n in ast.walk(node):
            if isinstance(n, ast.Assert) and isinstance(n.test, ast.Compare) and len(n.test.ops)==1 and len(n.test.comparators)==1:
                left=n.test.left; right=n.test.comparators[0]
                # literal assigned then compared to same literal
                if isinstance(left, ast.Name):
                    # find assignment
                    for s in ast.walk(node):
                        if isinstance(s, ast.Assign):
                            for t in s.targets:
                                if isinstance(t, ast.Name) and t.id==left.id and isinstance(s.value, ast.Constant) and isinstance(right, ast.Constant) and s.value.value==right.value:
                                    findings.append(Finding(
                                        rule_id='FW005', title='Hardcoded expected value disconnected from behavior', severity='high', confidence='medium',
                                        file=path, line=n.lineno, column=n.col_offset, evidence=_src_line(source,n.lineno),
                                        explanation='Assertion compares a variable assigned to a constant against the same constant (heuristic). This may not exercise real behavior.',
                                        remediation='Derive the expected value from the operation under test.', kind='heuristic'))
                                    break

    # dedupe by (rule_id,line)
    seen=set(); out=[]
    for f in findings:
        k=(f.rule_id,f.file,f.line)
        if k in seen: continue
        seen.add(k); out.append(f)
    return out

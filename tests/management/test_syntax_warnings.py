"""Guard against invalid escape sequences in the Management API sources."""

import pathlib
import warnings

SRC_ROOT = pathlib.Path(__file__).resolve().parents[2] / "src" / "auth0" / "management"


def test_management_sources_do_not_emit_syntax_warnings():
    offenders = []
    for path in sorted(SRC_ROOT.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", SyntaxWarning)
            try:
                compile(source, str(path), "exec")
            except SyntaxError as exc:
                offenders.append(f"{path.relative_to(SRC_ROOT)}: {exc}")
                continue
        for warning in caught:
            if issubclass(warning.category, SyntaxWarning):
                offenders.append(f"{path.relative_to(SRC_ROOT)}:{warning.lineno}: {warning.message}")
    assert not offenders, "invalid escape sequences found:\n" + "\n".join(offenders)

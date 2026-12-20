from pathlib import Path

from check_constraints import policy_changes, python_changes


def test_directives_are_code_or_comments_not_strings():
    before = 'example = "# type: ignore"\nvalue = 1  # noqa\n'
    after = before + (
        '@pytest.mark.skipif(True, reason="example")\n'
        "def test_case():\n"
        "    raise NotImplementedError  # type: ignore[attr-defined]\n"
    )
    assert sorted(python_changes(Path("test_demo.py"), before, after)) == [
        ("new-suppression", 5),
        ("test-skip", 3),
        ("unfinished-work", 5),
    ]


def test_preserve_each_test_and_assertion():
    path = Path("tests/test_demo.py")
    before = "def test_value():\n    assert double(2) == 4\n"
    assert list(python_changes(path, before, None)) == [("test-file-deleted", 1)]
    assert list(
        python_changes(path, before, before.replace("test_value", "helper"))
    ) == [
        ("test-removed", 1),
        ("assertion-removed", 2),
    ]
    changed = before.replace("== 4", "> 0")
    assert list(python_changes(path, before, changed)) == [("assertion-removed", 2)]
    assert list(python_changes(path, before, before.replace("== 4", "==4"))) == []


def test_policy_only_tightens():
    before = "| Passes | >= 2 | Run | Tests |\n| Skips | <= 1 | Diff | Skips |\n"
    tightened = before.replace(">= 2", ">= 3").replace("<= 1", "<= 0")
    assert list(policy_changes(before, tightened)) == []
    exception = (
        "## Exceptions\n| W1 | Skips | tests | Demo | QA-1 | Team | 2026-12-31 |\n"
    )
    assert list(policy_changes(tightened, before + exception)) == [
        ("threshold-loosened", 1),
        ("threshold-loosened", 2),
        ("new-exception", 4),
    ]
    assert list(policy_changes(before, "| Skips | <= 1 | Manual | Skips |\n")) == [
        ("rule-removed", 1),
        ("check-changed", 1),
    ]

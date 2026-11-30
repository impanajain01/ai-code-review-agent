from app.review_poster import build_review
from app.reviewer import Category, Finding, ReviewedFinding, Severity

DIFF = """diff --git a/app/example.py b/app/example.py
index 1111111..2222222 100644
--- a/app/example.py
+++ b/app/example.py
@@ -1,2 +1,3 @@
 import os
+import sys
 def main():
"""


def make(line: int) -> ReviewedFinding:
    return ReviewedFinding(
        "app/example.py",
        Finding(
            line=line,
            severity=Severity.high,
            category=Category.bug,
            title="Bad import",
            explanation="Unused.",
            suggestion="",
        ),
    )


def test_finding_on_added_line_becomes_inline_comment():
    body, comments = build_review([make(2)], DIFF)
    assert len(comments) == 1
    assert comments[0]["path"] == "app/example.py"
    assert comments[0]["line"] == 2
    assert comments[0]["side"] == "RIGHT"
    assert "Bad import" in comments[0]["body"]


def test_finding_outside_diff_goes_to_summary_not_comments():
    body, comments = build_review([make(99)], DIFF)
    assert comments == []
    assert "app/example.py:99" in body


def test_no_findings_gives_clean_summary():
    body, comments = build_review([], DIFF)
    assert comments == []
    assert "No issues" in body
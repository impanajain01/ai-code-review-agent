"""Turn findings into a GitHub review: inline comments plus a summary."""

from app.diff_parser import commentable_lines
from app.reviewer import ReviewedFinding, Severity

SEVERITY_ICON = {
    Severity.critical: "🚨",
    Severity.high: "🔴",
    Severity.medium: "🟠",
    Severity.low: "🟡",
}
SEVERITY_ORDER = [Severity.critical, Severity.high, Severity.medium, Severity.low]


def format_comment(item: ReviewedFinding) -> str:
    f = item.finding
    text = (
        f"**{SEVERITY_ICON[f.severity]} {f.severity.value.title()} · "
        f"{f.category.value}** — {f.title}\n\n{f.explanation}"
    )
    if f.suggestion:
        text += f"\n\n**Suggested fix:** {f.suggestion}"
    return text


def build_summary(findings: list[ReviewedFinding], unplaced: list[ReviewedFinding]) -> str:
    if not findings:
        return "### 🤖 AI Code Review\n\nNo issues found in this PR."

    counts = []
    for severity in SEVERITY_ORDER:
        n = sum(1 for i in findings if i.finding.severity == severity)
        if n:
            counts.append(f"{n} {severity.value}")

    lines = [
        "### 🤖 AI Code Review",
        "",
        f"Found {len(findings)} potential issue(s): {', '.join(counts)}.",
    ]
    if unplaced:
        lines += ["", "**Could not attach inline (line not part of the diff):**"]
        for item in unplaced:
            f = item.finding
            lines.append(f"- `{item.filename}:{f.line}`: {f.title}. {f.explanation}")
    return "\n".join(lines)


def build_review(
    findings: list[ReviewedFinding], diff_text: str
) -> tuple[str, list[dict]]:
    """Return (summary_body, inline_comments) ready to send to GitHub."""
    valid_lines = commentable_lines(diff_text)
    comments: list[dict] = []
    unplaced: list[ReviewedFinding] = []

    for item in findings:
        if item.finding.line in valid_lines.get(item.filename, set()):
            comments.append(
                {
                    "path": item.filename,
                    "line": item.finding.line,
                    "side": "RIGHT",  # the new version of the file
                    "body": format_comment(item),
                }
            )
        else:
            unplaced.append(item)

    return build_summary(findings, unplaced), comments
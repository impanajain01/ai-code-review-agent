"""The full review pipeline: fetch diff -> chunk -> review -> post."""

from app.diff_parser import parse_diff
from app.github_client import (
    fetch_pr_diff,
    get_installation_id,
    get_installation_token,
    post_review,
)
from app.review_poster import build_review
from app.reviewer import review_chunks


def review_pull_request(
    owner: str,
    repo: str,
    pr_number: int,
    commit_sha: str | None = None,
    post: bool = True,
) -> dict:
    """Review a PR. With post=False it's a dry run that posts nothing."""
    token = get_installation_token(get_installation_id(owner, repo))
    diff = fetch_pr_diff(owner, repo, pr_number, token)

    findings = review_chunks(parse_diff(diff))
    body, comments = build_review(findings, diff)

    if post:
        post_review(owner, repo, pr_number, token, body, comments, commit_sha)

    return {"body": body, "comments": comments}
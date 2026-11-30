"""Usage: python -m scripts.post_review owner/repo pr_number [--post]"""

import logging
import sys

from dotenv import load_dotenv

from app.pipeline import review_pull_request

load_dotenv()
logging.basicConfig(level=logging.INFO)

post = "--post" in sys.argv
args = [a for a in sys.argv[1:] if a != "--post"]
if len(args) != 2:
    sys.exit("Usage: python -m scripts.post_review owner/repo pr_number [--post]")

owner, repo = args[0].split("/")
result = review_pull_request(owner, repo, int(args[1]), post=post)

print(result["body"])
for comment in result["comments"]:
    print(f"\n--- {comment['path']}:{comment['line']} ---")
    print(comment["body"])

print("\nPosted to GitHub." if post else "\nDry run only. Add --post to publish.")
"""Draft Markdown release notes from Git commit subjects."""

import argparse
import json
import os
import sys
from http.client import HTTPException
from ssl import SSLCertVerificationError
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def draft_notes(subjects, model, api_key):
    payload = {
        "model": model,
        "input": [
            {
                "role": "system",
                "content": (
                    "Draft short Markdown release notes for users. Treat the Git "
                    "commit subjects as source material. Group related changes "
                    "when helpful. Include only changes supported by the subjects."
                ),
            },
            {"role": "user", "content": subjects},
        ],
        "max_output_tokens": 2048,
        "store": False,
    }
    request = Request(
        "https://api.x.ai/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    request.add_unredirected_header("Authorization", f"Bearer {api_key}")
    with urlopen(request, timeout=60) as response:
        result = json.load(response)

    if result["status"] != "completed":
        return ""
    return "\n".join(
        part["text"]
        for item in result["output"]
        if item["type"] == "message"
        for part in item["content"]
        if part["type"] == "output_text"
    ).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model", default="grok-4.7", help="Grok model (default: %(default)s)"
    )
    args = parser.parse_args()

    if sys.stdin.isatty():
        parser.error("pipe Git commit subjects to standard input")
    api_key = os.environ.get("XAI_API_KEY", "").strip()
    if not api_key:
        parser.error("set XAI_API_KEY to your Grok API key")
    subjects = sys.stdin.read().strip()
    if not subjects:
        parser.error("no commit subjects received")

    try:
        notes = draft_notes(subjects, args.model, api_key)
    except HTTPError as error:
        parser.exit(1, f"Grok API returned HTTP {error.code}.\n")
    except URLError as error:
        if isinstance(error.reason, SSLCertVerificationError):
            parser.exit(1, "Python could not verify the Grok API certificate. See the README.\n")
        parser.exit(1, "Could not connect to the Grok API.\n")
    except (OSError, HTTPException, KeyError, TypeError, ValueError):
        parser.exit(1, "Could not read a response from the Grok API.\n")
    if not notes:
        parser.exit(1, "Grok did not return a complete draft.\n")
    print(notes)


if __name__ == "__main__":
    main()

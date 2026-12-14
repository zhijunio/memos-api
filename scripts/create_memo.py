#!/usr/bin/env python3
"""Create one Memos memo from a Markdown file or stdin."""

import argparse
import json
import stat
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


DEFAULT_TOKEN_FILE = Path.home() / ".config/memos/token"


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        description="Create a Memos memo. The access token is read from a local file."
    )
    result.add_argument(
        "--base-url",
        required=True,
        help="Instance origin, for example https://memos.example.com",
    )
    result.add_argument("--token-file", type=Path, default=DEFAULT_TOKEN_FILE)
    result.add_argument("--content-file", required=True, help="Markdown file path, or - to read stdin")
    result.add_argument(
        "--visibility",
        choices=("PRIVATE", "PROTECTED", "PUBLIC", "SPACE"),
        default="PRIVATE",
    )
    result.add_argument("--space", help="Required when visibility is SPACE")
    return result


def read_token(path: Path) -> str:
    try:
        info = path.stat()
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("token path must be a regular file")
        if info.st_mode & 0o077:
            raise ValueError("token file permissions must be 600 or stricter")
        token = path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError) as error:
        raise ValueError(f"cannot read token file {path}: {error}") from error
    if not token:
        raise ValueError(f"token file is empty: {path}")
    return token


def read_content(source: str) -> str:
    try:
        content = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ValueError(f"cannot read Markdown content: {error}") from error
    if not content.strip():
        raise ValueError("Markdown content is empty")
    return content


def memo_endpoint(base_url: str) -> str:
    parsed = urlsplit(base_url.strip())
    if (
        parsed.scheme not in ("http", "https")
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("base URL must be an HTTP(S) origin without a path, query, or credentials")
    return f"{parsed.scheme}://{parsed.netloc}/api/memos"


def api_error_message(error: HTTPError, token: str) -> str:
    try:
        payload = json.loads(error.read())
    except (OSError, UnicodeError, json.JSONDecodeError):
        return f"Memos API returned HTTP {error.code}"

    status = payload.get("status") if isinstance(payload, dict) else None
    message = status.get("message") if isinstance(status, dict) else None
    if not isinstance(message, str) and isinstance(payload, dict):
        message = payload.get("message")
    if not isinstance(message, str) or not message.strip():
        return f"Memos API returned HTTP {error.code}"
    safe_message = message.replace(token, "[REDACTED]").replace("\n", " ")
    return f"Memos API returned HTTP {error.code}: {safe_message[:300]}"


def main() -> int:
    argument_parser = parser()
    args = argument_parser.parse_args()
    if args.visibility == "SPACE" and not args.space:
        argument_parser.error("--space is required when --visibility is SPACE")

    try:
        token = read_token(args.token_file.expanduser())
        content = read_content(args.content_file)
        endpoint = memo_endpoint(args.base_url)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2

    memo = {"content": content, "visibility": args.visibility, "state": "NORMAL"}
    if args.visibility == "SPACE":
        memo["space"] = args.space
    request = Request(
        endpoint,
        data=json.dumps(memo, ensure_ascii=False).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "memos-api-skill/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            payload = json.loads(response.read())
    except HTTPError as error:
        print(api_error_message(error, token), file=sys.stderr)
        return 1
    except URLError as error:
        print(f"Memos API request failed: {error.reason}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        print(f"Memos API response could not be read: {error}", file=sys.stderr)
        return 1

    name = payload.get("name") if isinstance(payload, dict) else None
    if not isinstance(name, str) or not name:
        print("Memos API returned success without a memo resource name", file=sys.stderr)
        return 1
    print(f"Created {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

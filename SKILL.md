---
name: memos-api
description: |
  Use the Memos 26.11.3 REST API to list, search, create, update, delete, or attach content to memos. Covers Bearer authentication, Spaces, comments, filters, pagination, update masks, and safe curl/Python examples. Trigger when the user asks to call, inspect, troubleshoot, or automate the Memos API.
---

# Memos API

## API scope

This skill targets the current stable Memos API, version `26.11.3`. Use the versioned [API reference](https://usememos.com/docs/api/26-11). The REST base is `/api`; requests and responses use JSON.

## Workflow

1. Set `MEMOS_BASE` to the instance origin, without a trailing slash, and keep the personal access token in `MEMOS_TOKEN` or a mode-`600` file.
2. Send `Authorization: Bearer $MEMOS_TOKEN` and a descriptive `User-Agent: memos-api-skill/1.0`. Check the HTTP status and JSON response; do not treat an empty or malformed response as success. A descriptive User-Agent may help with Cloudflare browser-signature filtering, but it cannot bypass site security rules.
3. Follow `nextPageToken` until empty. `ListMemos` includes comments; add `parent == null` for top-level memos only.
4. Use `updateMask` for partial updates. Include required Memo fields (`content`, `visibility`, and `state`) in the request body even when only another field changes.
5. For Space memos, set `space` to a resource name such as `spaces/team-notes` and `visibility` to `SPACE`. Get available names from `GET /api/spaces`.
6. Before creating or updating content, preserve only hashtags intended as Memos tags. Escape literal `#` in prose as `\#`; leave Markdown headings and code formatting intact.
7. Confirm the exact memo before deletion. Deleting a memo also deletes its comment subtree and owned resources.

## Common requests

For scheduled publishing, use the bundled helper. It reads the token from `~/.config/memos/token` by default, requires file mode `600`, and does not retry POST requests automatically.

```sh
python3 "${HERMES_SKILL_DIR}/scripts/create_memo.py" \
  --base-url 'https://memos.example.com' \
  --content-file "$MEMO_FILE" \
  --visibility PUBLIC
```

For a memo in a Space, pass the resource name, not the display title:

```sh
python3 "${HERMES_SKILL_DIR}/scripts/create_memo.py" \
  --base-url 'https://memos.example.com' \
  --content-file "$MEMO_FILE" \
  --visibility SPACE \
  --space 'spaces/team-notes'
```

Use `GET /api/spaces` to find the Space `name` for the authenticated user.

See `references/memos-api.md` for list, comment, update, delete, and attachment requests.

## Safety

- Never put tokens in source files, URLs, prompts, command output, or committed shell history. Redact credentials from diagnostics.
- Do not retry a create request when its result is ambiguous; check Memos first to avoid duplicates.
- Report the HTTP status and relevant API error message without secrets.

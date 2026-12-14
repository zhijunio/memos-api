# Memos API Quick Reference

Source: [Memos API Reference 26.11.3](https://usememos.com/docs/api/26-11)

Use JSON requests at `/api`. Authenticate with a personal access token in `Authorization: Bearer $MEMOS_TOKEN`.

## Memos

| Operation | Request |
| --- | --- |
| List | `GET /memos?pageSize=20&pageToken=...&filter=...` |
| Get | `GET /memos/{memo-id}` |
| Create | `POST /memos` |
| Update | `PATCH /memos/{memo-id}?updateMask=content,visibility` |
| Delete | `DELETE /memos/{memo-id}` |

### Users

List users with `GET /api/users`. Do not assume `/api/users/me` is a current-user route. In the tested instance, it returned a user lookup error, while `/api/users` returned a valid response.

### List and search

Follow `nextPageToken` until empty. `ListMemos` includes comments; use CEL filters such as `parent == null`, `content.contains("roadmap")`, or `space == "spaces/team-notes"`.

```sh
curl --fail-with-body --silent --show-error --get \
  -H "Authorization: Bearer $MEMOS_TOKEN" \
  -H "User-Agent: memos-api-skill/1.0" \
  --data-urlencode 'pageSize=20' \
  --data-urlencode 'filter=parent == null && content.contains("roadmap")' \
  "$MEMOS_BASE/api/memos"
```

### Create and Spaces

Visibility is `PRIVATE`, `PROTECTED`, `PUBLIC`, or `SPACE`; omitted visibility defaults to `PRIVATE`. New memos use state `NORMAL`. A Space memo requires `visibility: "SPACE"` and a `space` resource name. `GET /api/spaces` lists Spaces the authenticated user belongs to; use a returned `name` such as `spaces/team-notes`.

```json
{"content":"A note for the team","space":"spaces/team-notes","visibility":"SPACE","state":"NORMAL"}
```

For scheduled publishing, use `scripts/create_memo.py`. It reads `~/.config/memos/token` by default (mode `600`), sends Markdown unchanged, and does not retry POST requests. Pass `--visibility SPACE --space 'spaces/team-notes'` to place a memo in a Space.

### Comments

A comment is a memo with `parent: "memos/{memo-id}"`. Create it with `POST /api/memos` and include `content`, `visibility`, and `state`. Comments have their own visibility and Space placement. The parent must be readable and not archived.

Filter `parent == null` for top-level memos, or `parent == "memos/{memo-id}"` for replies.

### Update and delete

Pass `updateMask` with only fields to change. Include `content`, `visibility`, and `state` in the body even if unchanged. For Space or audience changes, include both `space` and `visibility` in the mask. Setting `attachments` or `relations` replaces the full set.

Deletion removes the memo's comment subtree, nested replies, and their owned resources; `force` does not prevent this. Confirm the target and scope before deleting.

## Attachments

Use `GET /attachments` to list, `POST /attachments` for inline content, and `POST /attachments:upload` for larger files. Follow the API reference for upload fields. Bind uploaded attachments before referencing them in Markdown. Updating the attachment set replaces the full set; `UpdateAttachment` changes the filename. Use `replaceAttachment` in the upload specification to replace managed content.

## Markdown tags

Memos extracts tags from `#word` in ordinary Markdown. Leave intended tags unescaped; escape literal hash signs in prose as `\#`. Markdown headings and code are not tags.

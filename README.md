# Memos API skill

A Codex skill for working with the Memos 26.11.3 REST API. It covers memo listing and search, Spaces, comments, updates, deletion, attachments, and safe token handling.

## Install

Clone this repository into your local skills directory:

```sh
git clone https://github.com/zhijunio/memos-api.git ~/.agents/skills/memos-api
```

Restart Codex or start a new conversation so it can discover the skill. Invoke it with `$memos-api`, or let Codex select it when a task clearly needs the Memos API.

## Included files

- `SKILL.md` describes when to use the skill and its API workflow.
- `references/memos-api.md` provides request examples for common API operations.
- `scripts/create_memo.py` creates a memo from a Markdown file or standard input.

## Create a memo

The helper requires Python 3. It reads the access token from `~/.config/memos/token` by default. The token file must be a regular file with permissions set to `600` or stricter.

```sh
python3 ~/.agents/skills/memos-api/scripts/create_memo.py \
  --base-url 'https://memos.example.com' \
  --content-file memo.md \
  --visibility PRIVATE
```

For a Space memo, pass the Space resource name returned by `GET /api/spaces`:

```sh
python3 ~/.agents/skills/memos-api/scripts/create_memo.py \
  --base-url 'https://memos.example.com' \
  --content-file memo.md \
  --visibility SPACE \
  --space 'spaces/team-notes'
```

The helper does not retry memo creation. If a request fails ambiguously, check Memos before trying again to avoid duplicate posts.

## Security

Keep personal access tokens out of source files, URLs, prompts, terminal output, and shell history. Store the token in a protected file and do not commit it. The helper redacts the token from API error messages.

## API reference

The skill targets Memos 26.11.3. See the [versioned Memos API reference](https://usememos.com/docs/api/26-11).

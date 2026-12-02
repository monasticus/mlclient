# Suggest a change to MLClient

Turn a requested CLI/Python capability, or a selected local implementation, into an
issue in `monasticus/mlclient`. Prepare a proposal only: no fork, branch or PR, no
changes to the user's code, no pushing their commits.

## Prepare the draft

1. Read the request and the installed API/help. For local changes, read the
   diff and base revision. Separate intended, implemented and verified behavior.
2. Check upstream: current capabilities, issue templates, related open and closed
   issues. If search is unavailable, say so instead of claiming no duplicate. For a
   relevant duplicate, show it and propose adding information there; never comment
   on it unasked.
3. Write the issue in English with [the template](../assets/suggestion.md): concrete
   CLI/Python examples and observable acceptance criteria. Drop sections that do
   not apply instead of inventing versions, tests or results. Include only
   small relevant snippets of local code; a full patch or private code needs the
   user's explicit decision.
4. Remove credentials, internal hostnames and sensitive document or log content.

Show the exact repository, title and body, and publish only after the user
approves that content. Invoking suggest authorizes preparing the draft, not posting
one the user has not seen.

## Publish, first route that works

1. **gh CLI**, if authenticated (`gh auth status`, never exposing credentials).
   Name the repository explicitly and pass the approved body as a file:

   ```sh
   gh issue create --repo monasticus/mlclient --title 'APPROVED TITLE' --body-file /path/to/proposal.md
   ```

   Do not request maintainer-only labels or assignees.

2. **REST**, if gh is unusable and a credential already exists (for example
   `GH_TOKEN` or `GITHUB_TOKEN`). Build the JSON with a serializer, keep the token
   in memory, set a timeout, and expect `201` with the issue URL (the token needs
   Issues write permission):

   ```http
   POST https://api.github.com/repos/monasticus/mlclient/issues
   Authorization: Bearer TOKEN
   Accept: application/vnd.github+json

   {"title": "APPROVED TITLE", "body": "APPROVED MARKDOWN"}
   ```

3. **Clipboard and browser**: copy the approved body, open
   `https://github.com/monasticus/mlclient/issues/new` and give the title; the user
   signs in, pastes and submits. Report "draft copied; form opened", not "issue
   created". If copying or opening fails, show the title, body and link, or the
   saved draft path.

Do not start a login, create a token or switch accounts. If a post may have reached
GitHub but failed or timed out, look for the issue before retrying or changing
route. Return the confirmed issue URL, or say that manual submission remains.

Reference: [create an issue](https://docs.github.com/en/rest/issues/issues#create-an-issue).

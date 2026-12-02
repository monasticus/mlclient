# Star MLClient

Star `https://github.com/monasticus/mlclient` for the user. Invoking star is the
request; a mention at the end of demo is only an invitation, so wait for the
user to ask. Use the current authorized account (resolve ambiguity first), never
switch accounts or remove an existing star.

1. **gh CLI**:

   ```sh
   gh api --method GET user/starred/monasticus/mlclient   # 204 starred, 404 not
   gh api --method PUT user/starred/monasticus/mlclient   # only if 404
   ```

   Treat auth and network errors as errors, not as "not starred".
2. **REST** with an existing credential, kept in memory: the same `GET`, then `PUT`
   on `https://api.github.com/user/starred/monasticus/mlclient`; success is 204.
   Fine-grained tokens need Starring write permission. Do not retry an uncertain
   mutation blindly.
3. **Manual**: open the repository page and ask the user to sign in and click Star
   (or give the link). Opening the page does not confirm a star.

Report already starred, confirmed, or the remaining manual step. Post no issue,
comment or PR.

Reference: [starring API](https://docs.github.com/en/rest/activity/starring#star-a-repository-for-the-authenticated-user).

# Security

## How secrets are handled

The only secret this project uses is an OpenRouter API key.

- **Where it lives.** In a file named `.env` at the root of the repository, or in the
  environment variable `OPENROUTER_API_KEY`. The file is git-ignored; `.env.example` shows
  the expected variables without any value.
- **How the code holds it.** The key is loaded into a `SecretStr`, so it does not appear in
  a repr, a dump or an error message. It is sent only in the authorisation header of requests
  to the OpenRouter API.
- **What is written to disk.** Every API response is redacted as soon as it arrives: the
  configured key and any text shaped like an OpenRouter key are replaced by `[REDACTED]`
  before the response reaches the cache, the raw log or `resultados.csv`. The raw logs under
  `data/raw/` are committed as evidence, so they are scrubbed once more before each line is
  written, together with the value of any credential field (such as `Authorization` or
  `api_key`). Run manifests and test fixtures never contain the key.
- **What is sent to the provider.** The prompts, the test cases and, for the judge, the
  answers to grade. Nothing else. The optional attribution headers (`HTTP_REFERER`, `APP_TITLE`) are absent unless they are set
  on purpose in `.env`.
- **Tests.** The test suite never touches the network and needs no key: a shared fixture
  blanks the key and blocks socket connections for every test.
- **Commits.** The pre-commit hooks include a private-key detector. It is a safety net, not
  a guarantee: check `git diff --staged` before committing.

## If a key is exposed

1. Revoke the key in the OpenRouter dashboard straight away and create a new one. Removing
   the key from a later commit is not enough, because it stays in the git history.
2. Put the new key in `.env` only.
3. If the key reached a public repository, treat everything it could pay for as compromised
   and review the usage log of the account.

## Reporting a vulnerability

Please do not open a public issue that contains a secret or the details of an exploitable
problem. Use the private vulnerability reporting of GitHub instead: on the repository page,
open the **Security** tab and choose **Report a vulnerability**. If that option is not
available, open an issue that says a private report is needed, without the details.

Only the latest commit on `main` is supported.

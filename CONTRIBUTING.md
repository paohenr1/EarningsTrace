# Contributing to EarningsTrace

## Report a problem

For suspected security vulnerabilities, [send a private report](https://github.com/paohenr1/EarningsTrace/security/advisories/new). Use a short example with dummy data and omit any credentials.

To report a problem, include your browser, operating system, how you opened the reader, what you expected and what happened. For a citation error, describe the punctuation, line breaks or speaker labels needed to reproduce it. Keep private transcripts, exports, credentials and browser profiles out of issues and pull requests.

## Submit a change

If you need a fork, clone your fork so you can push changes to it. Create a branch from `main` and [enable the commit checks](docs/development.md#check-a-change-locally) once per clone.

For a behavior change, add a regression case in `tests/` and run the [test suites](docs/development.md#run-the-checks). They use temporary browser profiles and simulated AI responses. No provider account is required.

Adding a company should require only transcript files. Keep company names, tickers and fiscal calendars out of general search, comparison and citation logic. The Microsoft demo owns its source links. For a new parsing rule, show that it also works with an unrelated issuer and preserves the original quote and line number.

Describe the user-visible change and the checks you ran in your pull request. For interface changes, include desktop and narrow-screen screenshots without personal data. If you add a file, review the public file list in `.githooks/pre-commit` and update it in the same pull request.

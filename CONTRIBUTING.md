# Contributing to EarningsTrace

## Report a problem

To report a problem, include your browser, operating system, how you opened the reader, what you expected and what happened. For a citation error, describe the punctuation, line breaks or speaker labels needed to reproduce it. Keep private transcripts, exports, credentials and browser profiles out of issues and pull requests.

## Submit a change

Fork the repository if you do not have write access. Create a branch from `main`, add a small regression case in `tests/` and run the [local checks](docs/development.md). They use temporary browser profiles and simulated AI responses. No provider account is required.

Adding a company should require only transcript files. Keep company names, tickers and fiscal calendars out of general search, comparison and citation logic. The Microsoft demo owns its source links. For a new parsing rule, show that it also works with an unrelated issuer and preserves the original quote and line number.

Describe the user-visible change and the checks you ran in your pull request. For interface changes, include desktop and narrow-screen screenshots without personal data. If you add a file, review the public file list in `.githooks/pre-commit` and update it in the same pull request.

# Contribute a change

Pick an item from [the backlog](BACKLOG.md). Describe your intended change before starting a large feature. Fork the repository and work on a short-lived branch. Use invented examples only.

Run the tests in the README and check both launchers when changing controls. Keep the model prompts and the displayed language separate. Add a regression test for a bug fix. The default ignore list excludes unknown files. Add a precise exception for each new source file after reviewing its contents.

Inspect `git diff --cached` before committing. Send one focused pull request describing user impact and test results. Contributions should be yours to license under MIT. Reviews consider behavior, privacy, readability and test evidence. Treat other contributors respectfully and keep criticism specific to the change.

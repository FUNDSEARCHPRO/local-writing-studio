# Your first pull request, step by step

This walkthrough is for a first time contributor. It follows one small change from claiming an issue to opening a pull request. Read [CONTRIBUTING.md](../CONTRIBUTING.md) first for the project rules. The commands below use `YOUR-USERNAME` and `docs/short-description` as placeholders. Replace them with your own values.

## 1. Claim the issue

Pick an issue labelled `good first issue` that nobody is working on yet. Comment on it before you start, for example:

> Hi, I would like to work on this issue. I will open a pull request shortly.

If someone has already claimed it, choose another issue instead of duplicating their work.

## 2. Fork and clone

Use the Fork button on the repository page to create your own copy, then clone your fork and move into it:

```bash
git clone https://github.com/YOUR-USERNAME/local-writing-studio.git
cd local-writing-studio
```

Add the original repository as a second remote called `upstream`, so you can update your fork later:

```bash
git remote add upstream https://github.com/FUNDSEARCHPRO/local-writing-studio.git
```

## 3. Create a branch

Make one branch for this one change, based on the latest `main`:

```bash
git checkout main
git pull upstream main
git checkout -b docs/short-description
```

## 4. Make a small edit

Change only the files the issue needs. If you are fixing documentation, re-read your text once for clarity and check that any links point where you expect.

## 5. Review what changed

See which files you touched, then stage only those files:

```bash
git status
git add path/to/changed-file
```

Now read the exact change that will be committed:

```bash
git diff --cached
```

Check this diff carefully. It should show only your intended change, with no unrelated edits, no secrets, and no personal data such as manuscripts, notes, API keys, or local file paths.

## 6. Run the tests

Run the project's test files before you commit. On Windows, from the repository root, using the virtual environment from the README, run:

```powershell
.venv\Scripts\python.exe -B test_community.py
.venv\Scripts\python.exe -B test_long.py
.venv\Scripts\python.exe -B test_remote_models.py -v
```

These are the test files the project's CI runs on Windows. For a documentation only change, also preview the rendered text and check that every link and instruction still points where you expect.

If a test fails, note the test name and the first line of the error. Fix failures caused by your change. If a failure also happens on a clean `main`, say so in your pull request instead of hiding it.

## 7. Commit and push

```bash
git commit -m "docs: describe your change in a few words"
git push origin docs/short-description
```

## 8. Open the pull request

On GitHub, open a pull request from your branch into `main` of the original repository. Write a short description that covers:

- What you changed and why.
- The issue it closes, for example `Closes #55`.
- How you tested it.

A test report can be as simple as this fictional example:

> Ran `.venv\Scripts\python.exe -B test_community.py`, `.venv\Scripts\python.exe -B test_long.py` and `.venv\Scripts\python.exe -B test_remote_models.py -v`: all tests passed. I also previewed the rendered text and checked the links. No real manuscripts or personal data were used; I tested with a made up sample text.

Never paste real manuscripts, private notes, tokens, or screenshots containing personal data into an issue or pull request. Use fictional sample text instead.

## 9. Respond to review

A maintainer may ask for changes. Push new commits to the same branch and the pull request updates automatically. Reply to each comment once you have addressed it, and thank the reviewer for their time.

That is the whole loop. Thank you for contributing.

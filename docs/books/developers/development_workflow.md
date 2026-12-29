# Development workflow

## Start a branch

[Fork AeroMAPS](https://github.com/AeroMAPS/AeroMAPS/fork) on GitHub.
Replace YOUR-USERNAME with your GitHub login. The clone sets up origin for
pushing to your fork. Add upstream to fetch changes from AeroMAPS.

```bash
git clone https://github.com/YOUR-USERNAME/AeroMAPS.git
cd AeroMAPS
git remote add upstream https://github.com/AeroMAPS/AeroMAPS.git
```

If you already have a clone, check the URLs with `git remote -v` and add
any missing remote. From a clean working tree, create a branch from the latest
upstream commit. Choose a descriptive branch name for your change.

```bash
git fetch upstream
git switch --no-track -c fix-example upstream/main
```

Follow the [project setup](project_setup.md#development-environment) from
the repository root. Add tests for changed behavior and update the
[documentation](../../index.md) alongside the code.

## Add a changelog note

AeroMAPS builds its changelog from short notes in `changelog/`, using
[towncrier](https://towncrier.readthedocs.io/). Add one file for your change,
named after the issue and the type of change, for example `225.misc.md`.
Without an issue, use a short name that starts with `+`. Put notes about models
in `changelog/models/` and notes about the web app in `changelog/app/`. The
types are `feat`, `added`, `changed`, `fixed`, `removed`, `breaking` and
`misc`, as listed in `towncrier.toml`.

## Check your changes

Run the tests and inspect the rendered documentation if you changed it:

```bash
uv run pytest tests
uv run mkdocs build
```

Stage the files you intend to submit, then check the staged diff and run
the project's hooks:

```bash
git add path/to/changed-file
git diff --cached --check
git diff --cached
uv run pre-commit run
```

If a hook rewrites files, review the edits with `git diff`, stage the changes
you want to include and run the checks again.

## Open a pull request

Commit the staged changes and push the branch to your fork:

```bash
git commit -m "Describe the change"
git push -u origin fix-example
```

On GitHub, select your branch on your fork as the source and
`AeroMAPS/AeroMAPS:main` as the base. Alternatively, with the GitHub CLI,
replace YOUR-USERNAME and the example branch name below:

```bash
gh pr create --repo AeroMAPS/AeroMAPS --base main --head YOUR-USERNAME:fix-example
```

Link the related issue, explain how to reproduce the problem and list the
checks you ran. For a change to model outputs, include the inputs and the
before and after results. Open a draft if you want feedback while work is
in progress. Request a review when the change is ready.

## Update an existing pull request

To bring in upstream changes, commit your work first, then merge the latest
main into your existing branch:

```bash
git switch fix-example
git fetch upstream
git merge upstream/main
```

Resolve any conflicts and finish the merge. Repeat the
[checks](#check-your-changes), then run `git push` to update the same pull request.

# Publish the verified checkout
The working directory is /workspace/automation-genesis on the build machine. To use another computer, download the Git bundle from the private preview's Quick start section and run the following in Bash.

```bash
git clone -b main automation-genesis.bundle automation-genesis
cd automation-genesis
gh auth login --hostname github.com --git-protocol https --web --scopes repo,workflow
bash scripts/publish.sh
```

Use the dharamdeep account. On a machine with an expired GH_TOKEN or GITHUB_TOKEN environment override, unset the stale override for the current shell before logging in. Never put a token in a ticket, chat or source file. The script checks the authenticated login, stops for existing repositories, creates the public project and pushes main using HTTPS. It enables Pages via Actions, dispatches the test and deploy workflow and checks public responses.

If stopped after creation, inspect the remote first. Do not recreate or overwrite it. In the repository Settings → Pages choose GitHub Actions as source if necessary. In Actions select Test and publish → Run workflow on main. Check the deployment log and visit https://dharamdeep.github.io/automation-genesis/ when complete.

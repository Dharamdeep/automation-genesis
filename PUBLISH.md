# Update the existing website

From the main branch of a clean, up-to-date GitHub Desktop clone, choose Repository → Open in Terminal. Run `git pull --ff-only ~/Downloads/automation-genesis.bundle main` if applying the supplied bundle. Review the incoming commit and click Push origin in GitHub Desktop. Alternatively run `sh scripts/publish.sh` using authenticated Git. Neither path creates a repository or forces an update.

In Settings → Pages choose GitHub Actions as the source. Check the Test and publish workflow on main. Only docs is deployed after tests pass. Open https://dharamdeep.github.io/automation-genesis/ in a private window and test the unfamiliar report and rejection path. If main has advanced, review changes before merging. To revert, revert the update commit and push the revert.

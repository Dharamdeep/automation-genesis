#!/bin/sh
set -eu
git push https://github.com/dharamdeep/automation-genesis.git HEAD:refs/heads/main
echo "Check https://github.com/dharamdeep/automation-genesis/actions for deployment."

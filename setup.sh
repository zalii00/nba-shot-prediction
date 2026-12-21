#!/bin/bash
# One-time setup. Run from Terminal:  bash setup.sh
set -e
cd "$(dirname "$0")"

if [ "$(uname)" = "Darwin" ] && ! xcode-select -p >/dev/null 2>&1; then
  echo "Your Mac needs Apple's command line tools (Python and git)."
  echo "Click Install in the window that opens, wait for it to finish, then run this again."
  xcode-select --install || true
  exit 1
fi

echo "1/4  Creating a private Python environment in .venv"
python3 -m venv .venv

echo "2/4  Installing packages (this can take a few minutes)"
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt

echo "3/4  Checking the data"
.venv/bin/python src/shots.py

echo "4/4  Starting git"
if [ ! -d .git ]; then
  git init --quiet
  git branch -M main 2>/dev/null || git symbolic-ref HEAD refs/heads/main
fi

echo
echo "Done. To open the notebook, run:"
echo "  .venv/bin/jupyter lab notebooks/01_load_and_explore.ipynb"

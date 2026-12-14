#!/bin/bash

# Set a default commit message or accept one as an argument
COMMIT_MSG="${1:-Auto deploy: $(date +'%Y-%m-%d %H:%M:%S')}"

git add .
git commit -m "$COMMIT_MSG"
git push -u origin main

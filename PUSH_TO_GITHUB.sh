#!/bin/bash
# ============================================================
# Push ai-sdet-framework to YOUR GitHub account
# ============================================================
# STEP 1: Create a new repo at https://github.com/new
#         Name it: ai-sdet-framework
#         Leave it EMPTY (no README, no .gitignore)
#
# STEP 2: Generate a Personal Access Token at:
#         https://github.com/settings/tokens/new
#         Scopes needed: repo (full)
#
# STEP 3: Run this script:
#         chmod +x PUSH_TO_GITHUB.sh
#         ./PUSH_TO_GITHUB.sh
# ============================================================

set -e

read -p "Enter your GitHub USERNAME (not email): " GITHUB_USER
read -s -p "Enter your GitHub Personal Access Token: " GITHUB_TOKEN
echo ""

REPO_NAME="ai-sdet-framework"
REMOTE_URL="https://${GITHUB_USER}:${GITHUB_TOKEN}@github.com/${GITHUB_USER}/${REPO_NAME}.git"

echo ""
echo "🔗 Setting remote origin..."
git remote add origin "$REMOTE_URL" 2>/dev/null || git remote set-url origin "$REMOTE_URL"

echo "🌿 Renaming branch to main..."
git branch -m master main 2>/dev/null || true

echo "🚀 Pushing to GitHub..."
git push -u origin main

echo ""
echo "✅ Done! Your project is live at:"
echo "   https://github.com/${GITHUB_USER}/${REPO_NAME}"

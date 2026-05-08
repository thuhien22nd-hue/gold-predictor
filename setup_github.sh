#!/bin/zsh
# Script tự động setup GitHub repo + push + bật Pages
# Chạy trong folder gold_predictor: ./setup_github.sh

set -e  # Exit khi có lỗi

echo "🚀 Gold Predictor - GitHub Setup Wizard"
echo "========================================"
echo ""

# Check git
if ! command -v git &> /dev/null; then
    echo "❌ Git chưa cài. Mac sẽ popup hỏi cài Xcode CLI Tools — bấm Install."
    git --version
    exit 1
fi

# Check gh CLI (optional but recommended)
if ! command -v gh &> /dev/null; then
    echo "⚠️  GitHub CLI (gh) chưa cài."
    read "INSTALL_GH?Cài luôn? Nhanh hơn nhiều so với HTTPS auth (y/n): "
    if [[ "$INSTALL_GH" == "y" ]]; then
        if ! command -v brew &> /dev/null; then
            echo "❌ Cần Homebrew để cài gh. Cài Homebrew tại https://brew.sh"
            exit 1
        fi
        brew install gh
    else
        echo "→ OK, dùng HTTPS auth (sẽ cần Personal Access Token)"
    fi
fi

# Get GitHub username
echo ""
read "GH_USERNAME?GitHub username của mày: "
read "REPO_NAME?Tên repo (default: gold-predictor): "
REPO_NAME=${REPO_NAME:-gold-predictor}

# Confirm
echo ""
echo "📋 Sẽ tạo repo: https://github.com/${GH_USERNAME}/${REPO_NAME}"
read "CONFIRM?OK? (y/n): "
[[ "$CONFIRM" != "y" ]] && { echo "Cancelled."; exit 0; }

# Login gh nếu có
if command -v gh &> /dev/null; then
    if ! gh auth status &> /dev/null; then
        echo ""
        echo "🔐 Login GitHub qua browser..."
        gh auth login --hostname github.com --git-protocol https --web
    fi
fi

# Init git nếu chưa
if [ ! -d .git ]; then
    echo ""
    echo "📦 Initializing git..."
    git init
    git branch -M main
fi

# Create repo qua gh CLI
if command -v gh &> /dev/null; then
    echo ""
    echo "🆕 Creating GitHub repo..."
    gh repo create "${GH_USERNAME}/${REPO_NAME}" --public --source=. --remote=origin --description "AI-powered gold price predictor with daily auto-updates" || \
        echo "⚠️  Repo có thể đã tồn tại, skip..."
else
    # Manual setup
    echo ""
    echo "📝 Manual setup needed:"
    echo "   1. Vào https://github.com/new"
    echo "   2. Repo name: ${REPO_NAME}"
    echo "   3. Public, KHÔNG add README"
    echo "   4. Create"
    read "DONE?Đã tạo xong? (y/n): "
    [[ "$DONE" != "y" ]] && exit 1
    
    git remote remove origin 2>/dev/null || true
    git remote add origin "https://github.com/${GH_USERNAME}/${REPO_NAME}.git"
fi

# Commit & push
echo ""
echo "📤 Committing & pushing..."
git add .
git diff --staged --quiet || git commit -m "Initial commit: gold predictor system"
git push -u origin main

# Enable Pages and permissions qua gh
if command -v gh &> /dev/null; then
    echo ""
    echo "⚙️  Enabling GitHub Actions write permissions..."
    gh api -X PUT "repos/${GH_USERNAME}/${REPO_NAME}/actions/permissions/workflow" \
        -f default_workflow_permissions='write' \
        -F can_approve_pull_request_reviews=true 2>/dev/null || echo "  (skipped, already set or no permission)"
    
    echo ""
    echo "▶️  Triggering first workflow run..."
    sleep 3
    gh workflow run daily_update.yml --repo "${GH_USERNAME}/${REPO_NAME}" 2>/dev/null || \
        echo "  (workflow sẽ chạy sau khi push được nhận xong)"
fi

# Final instructions
echo ""
echo "✅ DONE!"
echo "============================================"
echo ""
echo "🔗 Repo URL:        https://github.com/${GH_USERNAME}/${REPO_NAME}"
echo "🌐 Dashboard URL:   https://${GH_USERNAME}.github.io/${REPO_NAME}/"
echo "📊 Actions log:     https://github.com/${GH_USERNAME}/${REPO_NAME}/actions"
echo ""
echo "📋 BƯỚC THỦ CÔNG CUỐI CÙNG (1 phút):"
echo ""
echo "   1. Vào: https://github.com/${GH_USERNAME}/${REPO_NAME}/settings/pages"
echo "      → Source: 'GitHub Actions' (KHÔNG phải 'Deploy from branch')"
echo ""
echo "   2. Vào: https://github.com/${GH_USERNAME}/${REPO_NAME}/actions"
echo "      → Đợi workflow chạy xong (~5 phút)"
echo "      → Status xanh ✓ = OK"
echo ""
echo "   3. Mở: https://${GH_USERNAME}.github.io/${REPO_NAME}/"
echo "      → Dashboard live!"
echo ""
echo "💡 TIP: Add NewsAPI key tại Settings → Secrets → New (NEWSAPI_KEY) để có tin thật"
echo ""

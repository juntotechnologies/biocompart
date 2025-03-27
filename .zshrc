# Improved git add-commit-push alias that handles new branches
gacp() {
    git add .
    git commit -m "$1"
    current_branch=$(git symbolic-ref --short HEAD)
    if ! git rev-parse --abbrev-ref @{u} &>/dev/null; then
        git push --set-upstream origin $current_branch
    else
        git push
    fi
} 
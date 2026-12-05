#!/bin/bash
# Apply the repository settings this workflow expects. A repository created from the
# template copies the files but not the settings, so run this once per new CV:
#
#   tools/setup-github.sh                 # the repository of the current clone
#   tools/setup-github.sh owner/repo      # or name it
#
# It lists what it will change and asks before the first change (CV_SETUP_YES=1 skips the
# question, for scripts).
#
# Needs the GitHub CLI (gh) signed in as an admin of the repository. Branch protection on a
# private repository needs GitHub Pro (personal account) or Team (organisation).
set -euo pipefail
repo="${1:-$(gh repo view --json nameWithOwner --jq .nameWithOwner)}"
branch=$(gh api "repos/$repo" --jq .default_branch)
visibility=$(gh api "repos/$repo" --jq .visibility)
echo "This will change settings of $repo ($visibility, branch: $branch):"
echo "  - squash is the only way to merge; merged branches are deleted"
echo "  - branch protection on $branch is REPLACED: pull requests required, 'pdf-builds' must pass,"
echo "    no approving review needed, admins included. Stricter rules set earlier are lost."
if [ "$visibility" = public ]; then
  echo "  - workflow runs from all outside contributors wait for your approval"
  echo "  - secret scanning and push protection are switched on"
fi
if [ "${CV_SETUP_YES:-}" != 1 ]; then
  printf "Continue? [y/N] "; read -r answer
  case "$answer" in y|Y|yes) ;; *) echo "Nothing changed."; exit 1 ;; esac
fi

# Squash is the only merge button; merged branches are deleted; commit text comes from the PR.
gh api -X PATCH "repos/$repo" --silent \
  -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false \
  -F delete_branch_on_merge=true \
  -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=PR_BODY

# The default branch accepts only pull requests whose PDF build passed. Applies to admins too;
# force pushes and deletion are off. No approving review is required.
gh api -X PUT "repos/$repo/branches/$branch/protection" --silent --input - <<JSON
{
  "required_status_checks": {"strict": false, "contexts": ["pdf-builds"]},
  "enforce_admins": true,
  "required_pull_request_reviews": {"required_approving_review_count": 0},
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON

# A public repository gets pull requests from strangers. Their workflow runs build files of
# their choosing under this repository's name, so each one waits for an approval; and GitHub's
# free secret scanning is switched on. Neither is offered on a private repository of every plan,
# so both are left alone there. Run this script again after making a repository public.
if [ "$visibility" = public ]; then
  gh api -X PUT "repos/$repo/actions/permissions/fork-pr-contributor-approval" --silent \
    -f approval_policy=all_external_contributors \
    || echo "Could not set the approval rule: Settings → Actions → General → 'Require approval for all external contributors'."
  gh api -X PATCH "repos/$repo" --silent --input - <<JSON \
    || echo "Could not switch on secret scanning: Settings → Advanced Security."
{"security_and_analysis": {"secret_scanning": {"status": "enabled"}, "secret_scanning_push_protection": {"status": "enabled"}}}
JSON
fi

echo "Done: squash-only merges, pull requests required on $branch, 'pdf-builds' must pass."
echo "To give someone write access:  gh api -X PUT repos/$repo/collaborators/USERNAME -f permission=push"

# Pull Request / code review handoff

Checked: 10/12/2026.

- Repository: `https://github.com/TranThanhVyyy/ticket`
- Requested base: `main` (`2a45d70`)
- Feature branch: `feat/complete-must-requirements`
- PR #1 exists, but was merged into `evidence-verification`, not `main`.
- PR #1 has no review approvals or comments.
- PR #1 CI for `76f73aa` failed at Ruff. The failure was reproduced with Ruff 0.11 and fixed in the follow-up branch; no new GitHub CI run exists yet.
- Repository default branch reported by GitHub: `evidence-verification`.
- No GitHub CLI or authenticated token is available to create a new PR into `main` here.
- PR creation link: `https://github.com/TranThanhVyyy/ticket/pull/new/feat/complete-must-requirements`

## Required reviewer actions

1. Create a new PR with base `main` and compare `feat/complete-must-requirements`.
2. Inspect Django Template + HTMX, workflow, auth/RBAC, SLA, Celery/Redis, SMTP, Docker, migration/index/N+1 test and security.
3. Run `pytest -q`, `ruff check .`, Django checks and Compose config.
4. Record independent review comments and approval.
5. Only after approval may GIT-01/W7-01 become PASS and the PR be merged.

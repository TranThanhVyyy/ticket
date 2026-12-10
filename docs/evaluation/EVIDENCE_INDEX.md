# Evidence Index

| Requirement ID | Tuần | Yêu cầu | Mã nguồn | Test case | Minh chứng | Commit | Trạng thái |
|---|---:|---|---|---|---|---|---|
| ENV-01 | 0/1 | Python/Git/Docker/PostgreSQL/Redis | `docker-compose.yml`, `config/settings/` | `manage.py check` | Docker status, verification results | `28f3e4d` | PASS |
| GIT-01 | 1 | Branch/commit/PR/review | Git history | Git checks | `docs/PR_REVIEW_HANDOFF.md` | `28f3e4d` | PARTIAL |
| W2-01 | 2 | Requirements analysis | `docs/evaluation/artifacts/REQUIREMENTS_ANALYSIS.md` | acceptance criteria in artifact | same artifact | `28f3e4d` | PASS |
| W3-01 | 3 | Architecture/ERD/API/design | `docs/evaluation/artifacts/SYSTEM_DESIGN.md` | OpenAPI and model checks | architecture/ERD/sequence | `28f3e4d` | PASS |
| W4-01 | 4 | Django model/migration/admin | `apps/tickets/models.py`, `apps/tickets/migrations/` | workflow tests | migration plan | `28f3e4d` | PASS |
| W4-02 | 4 | CRUD/login/RBAC | `apps/tickets/views.py`, `apps/accounts/` | `apps/tickets/tests.py` | template screenshots | `28f3e4d` | PASS |
| W5-01 | 5 | PostgreSQL ORM/benchmark | `tools/benchmark_postgresql.py` | benchmark command | `docs/evaluation/TEST_RESULTS.md` | `28f3e4d` | PASS |
| W5-02 | 5 | N+1/index/transaction | `apps/tickets/models.py`, migration `0005` | `test_ticket_listing_uses_related_join_without_n_plus_one` | migration + benchmark | `28f3e4d` | PASS |
| W6-01 | 6 | DRF/JWT/permissions | `apps/tickets/api/`, `apps/accounts/api.py` | JWT/IDOR tests | OpenAPI schema | `28f3e4d` | PASS |
| W7-01 | 7 | Test/coverage/Ruff/review | `apps/tickets/tests.py`, `ruff.toml` | `pytest -q`, Ruff | `docs/VERIFICATION_RESULTS.md`, review checklist | `69392ec` | PARTIAL |
| W8-01 | 8 | Celery/Redis/retry/email | `apps/tickets/tasks.py`, `docker-compose.smtp.yml` | email/on_commit/SLA tests | Mailpit API result | `28f3e4d` | PASS |
| W8-02 | 8 | Background Excel/Beat | `apps/tickets/tasks.py`, settings schedule | export tests | Compose worker/Beat | `28f3e4d` | PASS |
| W9-01 | 9 | Template + HTMX | `templates/`, `apps/tickets/views.py` | `test_htmx_filter_returns_ticket_table_partial_only` | `docs/evaluation/TEST_RESULTS.md` | `28f3e4d` | PASS |

## Week 09 supplementary evidence

- Report: `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/TranThanhVy - Bao cao - Tuan 09.docx`
- Work log: `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/TranThanhVy - NKCV - Tuan 09.docx`
- Artifact: `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/Artifacts/WEEK_09_FRONTEND_TRACE.md`
- Test evidence: `reports/FINAL_SUBMISSION_CURRICULUM/Tuan_09/MinhChung/WEEK_09_TEST_EVIDENCE.md`
- Weekly summary: `docs/weekly/WEEK_09.md`

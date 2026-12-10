# Tuần 05 — ORM và PostgreSQL

- Giáo trình: ORM, filter/aggregate, N+1, index và transaction.
- Nguồn: `tools/benchmark_postgresql.py`, `apps/tickets/models.py`, migration `0005_ticket_status_created_idx.py`.
- Test: `test_ticket_listing_uses_related_join_without_n_plus_one` và benchmark rollback 10.000 ticket.
- Minh chứng: `reports/FINAL_SUBMISSION_CURRICULUM/Database/Benchmark/`.

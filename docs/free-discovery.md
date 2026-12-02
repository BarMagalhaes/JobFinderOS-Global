# Free discovery workflow

No Claude executable, API key, paid AI subscription, email access or scheduler is required for this command. Python and PyYAML are sufficient. Original Claude workflows are unchanged.

1. Copy config/global-search.example.yaml to config/ats_boards.yaml if absent. Register employer boards whose URLs have been verified against official careers pages. Empty registry is intentionally rejected.
2. Run python3 -m unittest discover -s tests -t .
3. Run python3 scripts/jobfinderos_free.py.
4. Upload the printed JSON report to your ChatGPT project. Ask for employer verification, Brazil hiring eligibility, contractor status, fit against your private résumé, and application packages for qualified opportunities.

The report includes all unique title decisions for recall auditing, matching descriptions, preliminary geographic classification, source timestamps, and errors. All results are unverified leads. No AI fit scores are invented. Greenhouse dates are unknown because the upstream adapter may substitute updated_at for first_published. Unknown timestamps are not fresh. Board failures produce a partial report and nonzero exit status. The reports directory is already gitignored. Never commit personal profiles or exports.

Limits: scans configured boards only, no automated employer discovery, no cross-run duplicate tracking, no headcount or scam validation, no semantic role classification, no auto-application. SmartRecruiters upstream adapter only reads its first page and lacks detailed descriptions. Title filter can miss unusual titles. Verify original postings and audit excluded rows in the pilot.

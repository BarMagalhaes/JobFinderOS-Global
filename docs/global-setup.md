# Global pilot setup

This fork adds opt-in Brazil remote screening to the discovery graph and a recruiter policy for international hiring. The original US mode remains unchanged unless enabled.

1. Clone this fork locally and follow upstream setup (Python 3.11+, Claude Code).
2. Copy config/global-search.example.yaml to config/ats_boards.yaml if that file does not exist. Otherwise merge the filters manually; preserve verified boards. The example starts with no employers deliberately. Use /onboard to fill private candidate files and register verified employer career pages; retain the Brazil filters.
3. Keep résumé evidence in config/private/ and private profile, wins and rubric files. Never commit those or populated vault notes. Already-tracked vault skeletons can still appear in git status; review staged files.
4. Run python3 -m unittest tests.test_global_eligibility, then python3 -m unittest discover -s tests -t .
5. Run python3 scripts/jobfinderos_discover.py --shadow, then /jobs-scout in Claude Code. Start with a small verified board list; manually check results against official postings. Do not enable scheduler or email before the pilot.
6. Review ambiguous roles separately. Geographic evidence does not prove employer willingness to contract in Brazil. The recruiter policy supplies the additional manual/agent verification and application workflow.

Limitations: regexes are deliberately conservative and incomplete; mixed regions and unusual wording need review. Web-sweep entries may lack descriptions; the scout must verify them. Freshness, headcount, legitimacy, and application preparation are agent instructions, not deterministic verification. No claim of comprehensive coverage. Legacy standalone poller is not the supported Brazil-mode entry point.

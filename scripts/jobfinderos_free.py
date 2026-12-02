#!/usr/bin/env python3
"""No-LLM discovery. Public ATS reads only; export for human review."""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from jfgraph.ats_adapters import FETCHERS, fetch_board, fetch_detail
from jfgraph.config import Filters, load_yaml
from jfgraph.gates import passes_leadership
from jfgraph.global_eligibility import brazil_location, contract_hint
from jfgraph.transport import LiveTransport, ThrottledTransport

ROOT = Path(__file__).resolve().parents[1]


def freshness(value, ats, now):
    # Greenhouse adapter can fall back to updated_at; never assert publication.
    if not value or ats == "greenhouse":
        return "unknown"
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            return "unknown"
        hours = (now - stamp).total_seconds() / 3600
    except (ValueError, TypeError, OverflowError):
        return "unknown"
    if hours < 0:
        return "unknown"
    return "within_72h" if hours <= 72 else "within_7d" if hours <= 168 else "older"


def scan(config, transport, now):
    filters = Filters.from_dict(config.get("filters"))
    if not filters.brazil_remote or not filters.function_terms:
        raise ValueError("Brazil mode and role keywords are required")
    boards = [b for b in config.get("boards", []) if b.get("enabled") is not False]
    if not boards:
        raise ValueError("No employer boards configured")
    results, audits, errors, seen = [], [], [], set()
    for board in boards:
        company = str(board.get("company", ""))
        ats, slug = board.get("ats"), board.get("slug")
        if not company or ats not in FETCHERS or not isinstance(slug, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", slug):
            errors.append({"company": company, "stage": "config", "error": "Invalid board"})
            continue
        try:
            postings = fetch_board(board, transport)
        except Exception as exc:
            errors.append({"company": company, "stage": "board", "error": str(exc)})
            continue
        for p in postings:
            key = (ats, p["req_id"])
            if key in seen:
                continue
            seen.add(key)
            ok, lane = passes_leadership(p["title"], filters)
            audit = {"company": company, "ats": ats, "req_id": p["req_id"],
                     "title": p["title"], "location": p["location"], "url": p["url"]}
            if not ok:
                audits.append({**audit, "decision": "title_excluded"})
                continue
            desc = ""
            try:
                desc = fetch_detail(p, transport)
            except Exception as exc:
                errors.append({"company": company, "req_id": p["req_id"], "stage": "detail", "error": str(exc)})
            status, reason = brazil_location(p["location"], desc)
            if status == "drop":
                audits.append({**audit, "decision": "geography_excluded", "reason": reason})
                continue
            url = urlsplit(p["url"])
            if url.scheme != "https" or not url.hostname:
                reason += "; missing valid HTTPS posting URL"
                status = "hub_flag"
            if not desc:
                status = "hub_flag"
                reason += "; description unavailable"
            results.append({**audit, "lane": lane, "geography": status, "reason": reason,
                            "hiring_eligibility": "unverified", "contract_hint": contract_hint(desc),
                            "posted_at_source_value": p.get("posted_at", ""),
                            "freshness": freshness(p.get("posted_at", ""), ats, now),
                            "description": desc, "compensation_source_text": p.get("comp_text", "")})
            audits.append({**audit, "decision": "review", "reason": reason})
    order = {"within_72h": 0, "within_7d": 1, "unknown": 2, "older": 3}
    results.sort(key=lambda r: (r["geography"] != "clean", r["lane"] != "A", order[r["freshness"]], r["company"], r["title"]))
    return {"generated_at": now.isoformat(), "board_count": len(boards), "unique_postings": len(seen),
            "review_count": len(results), "errors": errors, "jobs": results, "audit": audits}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "ats_boards.yaml")
    args = parser.parse_args()
    try:
        cfg = load_yaml(args.config)
        now = datetime.now(timezone.utc)
        report = scan(cfg, ThrottledTransport(LiveTransport()), now)
        folder = ROOT / "reports"
        folder.mkdir(exist_ok=True)
        output = folder / ("global-" + now.strftime("%Y%m%dT%H%M%S%fZ") + ".json")
        with output.open("x", encoding="utf-8") as fp:
            json.dump(report, fp, ensure_ascii=False, indent=2)
        print(f"Boards: {report['board_count']}; postings: {report['unique_postings']}; review: {report['review_count']}; errors: {len(report['errors'])}")
        print(f"Upload this report to ChatGPT for review: {output}")
        if report["errors"]:
            print("Partial run: inspect errors in report.", file=sys.stderr)
            return 1
        if not report["jobs"]:
            print("No matching jobs on configured boards.")
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Search failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

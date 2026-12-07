import unittest
from datetime import datetime, timezone
from jobfinderos_free import scan, freshness
from jfgraph.transport import DictTransport, TransportError
from jfgraph.ats_adapters import BOARD_URLS

NOW = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
BOARD = {"company": "Example", "ats": "lever", "slug": "example"}
CFG = {"filters": {"brazil_remote": True, "leadership_only": False,
                   "function_terms": "program manager", "priority_function_terms": "program manager"},
       "boards": [BOARD]}
URL = BOARD_URLS["lever"].format(slug="example")


def job(id, title, loc, desc):
    return {"id": id, "text": title, "categories": {"location": loc},
            "descriptionPlain": desc, "hostedUrl": "https://jobs.lever.co/example/" + id}


class FreeDiscoveryTests(unittest.TestCase):
    def test_scan(self):
        good = job("1", "Program Manager", "Remote - Brazil", "Independent contractor")
        rows = [good, good, job("2", "Program Manager", "Remote - US", "US only"),
                job("3", "Engineer", "Remote - Brazil", ""),
                job("4", "Program Manager", "Remote", "")]
        report = scan(CFG, DictTransport({URL: rows}), NOW)
        self.assertEqual(report["unique_postings"], 4)
        self.assertEqual(report["review_count"], 2)
        self.assertEqual(report["jobs"][0]["hiring_eligibility"], "unverified")
        self.assertEqual(report["jobs"][1]["geography"], "hub_flag")
        self.assertEqual(report["errors"], [])

    def test_failure_and_empty(self):
        report = scan(CFG, DictTransport({URL: TransportError("offline")}), NOW)
        self.assertEqual(report["review_count"], 0)
        self.assertEqual(len(report["errors"]), 1)
        self.assertEqual(scan(CFG, DictTransport({URL: []}), NOW)["review_count"], 0)
        with self.assertRaises(ValueError):
            scan({**CFG, "boards": []}, DictTransport({}), NOW)

    def test_freshness(self):
        self.assertEqual(freshness("", "lever", NOW), "unknown")
        self.assertEqual(freshness("2026-11-29T12:00:00+00:00", "lever", NOW), "within_72h")
        self.assertEqual(freshness("2026-11-25T12:00:00+00:00", "ashby", NOW), "within_7d")
        self.assertEqual(freshness("2026-11-24T12:00:00+00:00", "ashby", NOW), "older")
        self.assertEqual(freshness("2026-12-02T12:00:00+00:00", "greenhouse", NOW), "unknown")
        self.assertEqual(freshness("2026-12-03T12:00:00+00:00", "lever", NOW), "unknown")

    def test_legal_innovation_titles_in_brazil_mode(self):
        titles = ["Legal Technology & Operations Manager",
                  "Legal Operations and Innovation Manager",
                  "Senior Manager, Legal AI Operations",
                  "Legal Innovation Manager", "Legal Transformation Manager",
                  "Head of Legal Operations", "Legal Technology Program Manager",
                  "Legal AI Enablement Manager", "Legal Systems & Innovation Manager",
                  "Legal Technology Portfolio Manager"]
        rows = [job(str(i), title, "Remote - Brazil", "Independent contractor")
                for i, title in enumerate(titles)]
        rows += [job("us", titles[0], "Remote - US", "US only"),
                 job("other", "Software Engineer", "Remote - Brazil", "")]
        report = scan(CFG, DictTransport({URL: rows}), NOW)
        self.assertEqual(report["review_count"], len(titles))
        self.assertEqual({j["title"] for j in report["jobs"]}, set(titles))
        self.assertTrue(all(j["lane"] == "A" for j in report["jobs"]))
        from jfgraph.config import Filters
        from jfgraph.gates import passes_leadership
        self.assertFalse(passes_leadership(titles[0], Filters.from_dict({
            "brazil_remote": False, "leadership_only": False,
            "function_terms": "program manager"}))[0])

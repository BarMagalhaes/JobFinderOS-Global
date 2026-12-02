"""Conservative location screening for Brazil-based remote candidates.

A positive result means location evidence, not confirmed contractor eligibility.
Unrecognized or conflicting language needs human verification.
"""
from __future__ import annotations

import re

BRAZIL = re.compile(r"\b(brazil|brasil|latam|latin america|south america|worldwide|globally|global remote|remote global|anywhere in the world|work from anywhere)\b", re.I)
REMOTE = re.compile(r"\b(remote|worldwide|work from anywhere|anywhere in the world)\b", re.I)
RESTRICTED = re.compile(r"\b(us|usa|u\.s\.|united states|canada|north america|emea|europe|uk|united kingdom|apac|asia|australia|india|africa|mexico|argentina|colombia|chile|portugal|germany|france|spain)\b", re.I)
EXCLUDED = re.compile(r"\b(?:excluding|except|not available in|cannot hire in|no applicants from)\s+(?:the\s+)?(?:brazil|brasil|latam|latin america|south america)\b", re.I)
REQUIRED = re.compile(r"\b(?:must|only|required to)\b[^.!?\n]{0,65}\b(?:based|located|reside|live|residency|work authorization|authorized to work)\b[^.!?\n]{0,45}\b(?:united states|usa|us|u\.s\.|canada|uk|united kingdom|europe|emea|north america|apac)\b|\b(?:us|u\.s\.|usa|united states|canada|uk|eu|emea|apac)[ -]only\b", re.I)
ONSITE = re.compile(r"\b(on[ -]?site|hybrid|in[ -]office)\b", re.I)
CONTRACT = re.compile(r"\b(independent contractor|b2b|business.to.business|contractor|pj)\b", re.I)


def brazil_location(location: str, description: str = "") -> tuple[str, str]:
    """Return clean, hub_flag (review), or drop with a reason."""
    loc = location or ""
    desc = description or ""
    if EXCLUDED.search(loc) or EXCLUDED.search(desc):
        return "drop", "Brazil/LATAM explicitly excluded"
    if REQUIRED.search(loc) or REQUIRED.search(desc):
        return "drop", "foreign residency/work authorization restriction"
    if ONSITE.search(loc):
        return "drop", "onsite or hybrid location"
    if BRAZIL.search(loc) and REMOTE.search(loc):
        if RESTRICTED.search(loc):
            return "hub_flag", "mixed regions; verify Brazil eligibility"
        return "clean", "Brazil-compatible remote geography; contract eligibility unverified"
    if RESTRICTED.search(loc) and not BRAZIL.search(loc):
        return "drop", "listed geography excludes Brazil"
    if BRAZIL.search(loc) and REMOTE.search(desc) and not ONSITE.search(loc):
        return "hub_flag", "Brazil-compatible region; verify remote arrangement"
    if REMOTE.search(loc) or not loc:
        return "hub_flag", "remote scope or location unclear; verify Brazil eligibility"
    return "hub_flag", "location not confirmed remote from Brazil"


def contract_hint(description: str) -> str:
    return "contractor mentioned; verify applicability to Brazil" if CONTRACT.search(description or "") else "contract type unverified"

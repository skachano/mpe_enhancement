"""Read-only loader for ~/code/personal/tarraconian_hre 867 barony audit & register data.

Strictly extracts historical attestation, anachronism flags, and pre-867 names/replacements;
never imports Tarraconian phonological sound laws, House Kestenholz rules, or x_script_* dynamic data.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

VALID_ANACHRONISM_TYPES: frozenset[str] = frozenset(
    {
        "attested_pre_867",
        "post_867_eponym",
        "renamed_post_867",
        "modern_anachronism",
        "early_modern_foundation",
        "high_late_medieval_attestation",
        "fictional_placeholder",
        "unattested_indigenous_or_minor",
        "unmatched_mpe_province",
    }
)

# Reject Tarraconian Chancellery phonology, articles, Germanized calques, and dynamic script keys.
TARRACONIAN_PHONOLOGY_RE = re.compile(
    r"[âêîôûÂÊÎÔÛ]|^(?:dem|van)\s+|(?:burch|berch)\b|cn_tarr_|x_script_|^Magistrat\s+van\b|"
    r"(?:gouwe|ouwe|stat|vort|warde)\b|-in-dem-|-an-der-|^Nieper-Furt$|"
    r"(?:Schalouwen|Heidemarch|Nortmarch|Virdelant|Sommerlant|Osnabrücke|Brücke)|"
    r"(?:Tsch|dsch)|"
    r"\b(?:Wasse|Nanumbe|Daboje|Igane|Jagbe|Igale|Idschou|Kjadje|Bautschi|Titschitt|Dakadschalan)\b",
    re.IGNORECASE,
)

_YEAR_AD_RE = re.compile(r"\((\d+)\s+AD\)")
_BACKTICK_RE = re.compile(r"`([^`]+)`")
_TRAILING_PAREN_RE = re.compile(r"\(([^)]+)\)\s*$")
_INNER_PAREN_RE = re.compile(r"\s*\(([^)]+)\)")
_SUBSTRATE_BOILERPLATE_RE = re.compile(r"\s*River Basin / Territorial Substrate$")
_EARLY_MODERN_MARKER_RE = re.compile(
    r"\b(?:16th|17th|18th|19th|20th|modern|1999)\b", re.IGNORECASE
)


def is_clean_pre_867_candidate(name: str) -> bool:
    """Return True if `name` is non-empty and free of Tarraconian chancellery markers."""
    s = name.strip()
    if not s:
        return False
    return not bool(TARRACONIAN_PHONOLOGY_RE.search(s))


def _sanitize_option_b_substrate(raw_substrate: str) -> str | None:
    """Strip Option B substrate boilerplate and reject Tarraconian phonological forms."""
    sub = _SUBSTRATE_BOILERPLATE_RE.sub("", raw_substrate).strip()
    sub = re.sub(r"\s+River\s+River\s*/\s*Basin$", " River", sub).strip()

    # Some non-generic Option B entries include an inline `(Native / Tarraconian)` gloss.
    # Strip or filter out Tarraconian alternatives inside that parenthetical while keeping clean forms.
    def _clean_inner_paren(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        if "/" in inner:
            parts = [p.strip() for p in inner.split("/") if is_clean_pre_867_candidate(p)]
            return f" ({' / '.join(parts)})" if parts else ""
        return f" ({inner})" if is_clean_pre_867_candidate(inner) else ""

    sub = _INNER_PAREN_RE.sub(_clean_inner_paren, sub).strip()
    return sub if is_clean_pre_867_candidate(sub) else None


@dataclass(frozen=True)
class BaronyHistoricity:
    barony_key: str
    anachronism_type: str
    is_historical_at_867: bool | None
    first_mention_year: int | None
    pre_867_historical_names: tuple[str, ...]
    source_url: str | None


@dataclass(frozen=True)
class CountyRegisterEntry:
    county_key: str
    de_jure_kingdom: str
    anachronism_type: str
    is_historical_at_867: bool
    attestation_year: int | None
    option: str  # "A" | "B"
    barony_ref: str | None
    curated_candidates: tuple[str, ...]
    is_generic_substrate: bool
    justification: str


def load_tarraconian_barony_audits(
    anachronicity_dir: Path,
    replacements_dir: Path | None = None,
) -> dict[str, BaronyHistoricity]:
    """Load barony_audit_e_*.json files keyed by `barony_key` (`b_*`).

    Returns an empty dict if `anachronicity_dir` does not exist.
    """
    if not anachronicity_dir.is_dir():
        return {}

    replacements_by_key: dict[str, list[str]] = {}
    if replacements_dir is not None and replacements_dir.is_dir():
        for path in sorted(replacements_dir.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            entries = (
                raw.get("replacements")
                or raw.get("baronies")
                or (raw if isinstance(raw, list) else [])
            )
            if isinstance(entries, dict):
                entries = list(entries.values())
            for item in entries:
                if not isinstance(item, dict):
                    continue
                bkey = item.get("barony_key")
                if not bkey:
                    continue
                for field_name in ("replacement_name", "natural_name", "tribal_name", "pre_867_name"):
                    val = item.get(field_name)
                    if isinstance(val, str) and is_clean_pre_867_candidate(val):
                        replacements_by_key.setdefault(bkey, []).append(val.strip())

    audits: dict[str, BaronyHistoricity] = {}
    for path in sorted(anachronicity_dir.glob("barony_audit_*.json")):
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        baronies = raw.get("baronies")
        if isinstance(baronies, dict):
            iterable: list[dict[str, Any]] = list(baronies.values())
        elif isinstance(baronies, list):
            iterable = baronies
        else:
            continue

        for entry in iterable:
            if not isinstance(entry, dict):
                continue
            bkey = entry.get("barony_key")
            if not isinstance(bkey, str) or not bkey.startswith("b_"):
                continue

            hist_names: list[str] = []
            for hn in entry.get("historical_names") or []:
                candidate = (
                    hn["name"].strip()
                    if isinstance(hn, dict) and isinstance(hn.get("name"), str)
                    else (hn.strip() if isinstance(hn, str) else "")
                )
                if candidate and is_clean_pre_867_candidate(candidate) and candidate not in hist_names:
                    hist_names.append(candidate)
            for rep in replacements_by_key.get(bkey, []):
                if rep not in hist_names:
                    hist_names.append(rep)

            is_hist = entry.get("is_historical_at")
            hist_867 = is_hist.get("867") if isinstance(is_hist, dict) else None
            first_year = entry.get("first_mention_year")
            if not isinstance(first_year, int) or isinstance(first_year, bool):
                first_year = None

            raw_atype = str(entry.get("anachronism_type") or "").strip()
            if raw_atype not in VALID_ANACHRONISM_TYPES:
                raw_atype = "unattested_indigenous_or_minor"

            audits[bkey] = BaronyHistoricity(
                barony_key=bkey,
                anachronism_type=raw_atype,
                is_historical_at_867=hist_867 if isinstance(hist_867, bool) else None,
                first_mention_year=first_year,
                pre_867_historical_names=tuple(hist_names),
                source_url=(
                    entry.get("source_url")
                    if isinstance(entry.get("source_url"), str)
                    else None
                ),
            )

    return audits


def _classify_register_anachronism(
    reason: str, attestation_year: int | None
) -> tuple[str, bool]:
    """Map Section 4 discrepancy reason & year to schema anachronism_type and is_historical_at_867."""
    is_hist_867 = (
        (attestation_year is not None and attestation_year <= 867)
        or ("Validated Pre-867" in reason)
    )
    if is_hist_867:
        return "attested_pre_867", True

    lower = reason.lower()
    if "named after" in lower or "eponym" in lower:
        return "post_867_eponym", False
    if "renamed" in lower:
        return "renamed_post_867", False
    if (attestation_year is not None and attestation_year >= 1500) or _EARLY_MODERN_MARKER_RE.search(reason):
        return "early_modern_foundation", False
    if (attestation_year is not None and attestation_year > 867) or "high medieval" in lower:
        return "high_late_medieval_attestation", False
    return "unattested_indigenous_or_minor", False


def load_tarraconian_discrepancy_register(register_path: Path) -> dict[str, CountyRegisterEntry]:
    """Parse Section 4 of `audit_discrepancy_register.md` keyed by `c_<key>`.

    Strictly consumes columns 1 (County Key), 3 (De Jure Kingdom), 5 (Discrepancy / Mismatch Reason),
    6 (Final Historical Resolution), and 9 (Historical & Etymological Justification).
    Excludes Tarraconian Chancellery columns (2, 7, 8), House Kestenholz, dynamic cultures,
    and any phonological rewrites matching `TARRACONIAN_PHONOLOGY_RE`.
    """
    if not register_path.is_file():
        return {}

    text = register_path.read_text(encoding="utf-8", errors="replace")
    marker = "## 4. Master Title Discrepancy & Resolution Register"
    if marker not in text:
        return {}
    sec4 = text.split(marker, 1)[1]

    entries: dict[str, CountyRegisterEntry] = {}
    for line in sec4.splitlines():
        if not line.startswith("| `c_"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) < 9:
            continue

        ckey = cols[0].strip("` ").strip()
        if not ckey.startswith("c_"):
            continue
        kingdom = cols[2].strip("` ").strip()
        reason = cols[4]
        resolution = cols[5]
        chancellery_name = re.sub(r"^\*\*Magistrat\s+van\s+", "", cols[6]).rstrip("*").strip()
        justification = cols[8]

        year_match = _YEAR_AD_RE.search(reason)
        attestation_year = int(year_match.group(1)) if year_match else None
        anachronism_type, is_hist_867 = _classify_register_anachronism(reason, attestation_year)

        option = "A" if "**Option A:**" in resolution else "B"
        bt_match = _BACKTICK_RE.search(resolution)
        bt_val = bt_match.group(1).strip() if bt_match else ""
        paren_match = _TRAILING_PAREN_RE.search(resolution)
        paren_val = paren_match.group(1).strip() if paren_match else ""

        barony_ref: str | None = None
        is_generic_substrate = False
        candidates: list[str] = []
        county_stem = ckey[2:].replace("_", " ").lower()

        def _is_denied_chancellery(cand: str) -> bool:
            if not chancellery_name:
                return False
            if (option == "B" or barony_ref is None) and cand == chancellery_name:
                return cand.lower() != county_stem
            return False

        if option == "A":
            if bt_val.startswith("b_"):
                barony_ref = bt_val
            if paren_val:
                for part in paren_val.split("/"):
                    cand = part.strip()
                    if (
                        is_clean_pre_867_candidate(cand)
                        and not _is_denied_chancellery(cand)
                        and cand not in candidates
                    ):
                        candidates.append(cand)
        else:
            is_generic_substrate = "River Basin / Territorial Substrate" in resolution
            if bt_val:
                cleaned = _sanitize_option_b_substrate(bt_val)
                if (
                    cleaned is not None
                    and not _is_denied_chancellery(cleaned)
                    and cleaned not in candidates
                ):
                    candidates.append(cleaned)

        entries[ckey] = CountyRegisterEntry(
            county_key=ckey,
            de_jure_kingdom=kingdom,
            anachronism_type=anachronism_type,
            is_historical_at_867=is_hist_867,
            attestation_year=attestation_year,
            option=option,
            barony_ref=barony_ref,
            curated_candidates=tuple(candidates),
            is_generic_substrate=is_generic_substrate,
            justification=justification,
        )

    return entries


def resolve_mpe_barony_historicity(
    barony_key: str,
    mpe_county_key: str | None,
    mpe_county_capital: str | None,
    barony_audits: dict[str, BaronyHistoricity],
    discrepancy_register: dict[str, CountyRegisterEntry],
) -> dict[str, Any]:
    """Resolve 867 historicity metadata for an MPE barony using 3-tier join precedence.

    Priority 1: Exact `barony_key` in `barony_audits` (`barony_audit_*.json`).
    Priority 2: `mpe_county_key` in `discrepancy_register` when `barony_key` is the
                county seat (`barony_key == mpe_county_capital` or `b_<county_stem>`)
                or matches `entry.barony_ref`.
    Priority 3: Unmatched MPE province (`unmatched_mpe_province`).
    """
    audit = barony_audits.get(barony_key)
    if audit is not None:
        return {
            "tarraconian_audit_match": audit.barony_key,
            "anachronism_type": audit.anachronism_type,
            "is_historical_at_867": audit.is_historical_at_867,
            "first_mention_year": audit.first_mention_year,
            "pre_867_historical_names": list(audit.pre_867_historical_names),
            "replacement_applied": None,
            "exception_reason": None,
            "source_url": audit.source_url,
        }

    if mpe_county_key and mpe_county_key in discrepancy_register:
        reg = discrepancy_register[mpe_county_key]
        is_county_seat = (
            (mpe_county_capital is not None and barony_key == mpe_county_capital)
            or (barony_key == f"b_{mpe_county_key[2:]}")
        )
        if is_county_seat or (reg.barony_ref is not None and reg.barony_ref == barony_key):
            return {
                "tarraconian_audit_match": mpe_county_key,
                "anachronism_type": reg.anachronism_type,
                "is_historical_at_867": reg.is_historical_at_867,
                "first_mention_year": reg.attestation_year,
                "pre_867_historical_names": list(reg.curated_candidates),
                "replacement_applied": None,
                "exception_reason": None,
                "source_url": None,
            }

    return {
        "tarraconian_audit_match": None,
        "anachronism_type": "unmatched_mpe_province",
        "is_historical_at_867": None,
        "first_mention_year": None,
        "pre_867_historical_names": [],
        "replacement_applied": None,
        "exception_reason": None,
        "source_url": None,
    }

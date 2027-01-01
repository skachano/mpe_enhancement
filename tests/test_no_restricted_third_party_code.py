"""Compliance guard tests ensuring the public base repo contains zero CE or EPE code."""

from __future__ import annotations

import re
from pathlib import Path

from tools.config import get_paths

_FORBIDDEN_MOD_NAME_PATTERNS = [
    re.compile(r"^00_wap_", re.I),
    re.compile(r"^50_title_holders_ce\.txt$", re.I),
    re.compile(r"^00_ce_", re.I),
    re.compile(r"^ce_", re.I),
    re.compile(r"_ce_", re.I),
    re.compile(r"^DE_", re.I),
    re.compile(r"^CE_geographical_region\.txt$", re.I),
    re.compile(r"cultural_flavor_expanded", re.I),
    re.compile(r"^xEPE_", re.I),
]

_FORBIDDEN_TOOL_TOKENS = (
    "2829397295",
    "2507209632",
    "xEPE_clothing_triggers",
    "50_title_holders_ce",
    "DE_on_actions",
    "CE_geographical_region",
    "mpe867_ce_867_culture_bridge",
)


def _extract_culture_keys(root: Path) -> set[str]:
    cdir = root / "common" / "culture" / "cultures"
    keys: set[str] = set()
    if not cdir.is_dir():
        return keys
    head_re = re.compile(r"^([a-z0-9_-]+)\s*=\s*\{")
    for p in cdir.glob("*.txt"):
        depth = 0
        for line in p.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            s = line.split("#", 1)[0].strip()
            if not s:
                continue
            if depth == 0:
                m = head_re.match(s)
                if m:
                    keys.add(m.group(1))
            depth += s.count("{") - s.count("}")
            if depth < 0:
                depth = 0
    return keys


def test_mod_contains_no_ce_or_epe_files() -> None:
    paths = get_paths()
    mod_dir = paths.mod_output_dir
    assert mod_dir.is_dir()

    offending: list[str] = []
    for p in sorted(mod_dir.rglob("*")):
        if not p.is_file():
            continue
        if any(pat.search(p.name) for pat in _FORBIDDEN_MOD_NAME_PATTERNS):
            offending.append(p.relative_to(mod_dir).as_posix())

    assert not offending, f"Found forbidden CE/EPE files in public base mod: {offending}"


def test_tools_contain_no_ce_or_epe_references() -> None:
    paths = get_paths()
    tools_dir = paths.workspace_root / "tools"
    offending: list[str] = []

    for p in sorted(tools_dir.rglob("*.py")):
        txt = p.read_text(encoding="utf-8", errors="replace")
        for tok in _FORBIDDEN_TOOL_TOKENS:
            if tok in txt:
                offending.append(f"{p.relative_to(paths.workspace_root)} contains {tok!r}")

    assert not offending, f"Found forbidden CE/EPE references in tools/: {offending}"


def test_history_uses_only_vanilla_and_mpe_cultures() -> None:
    paths = get_paths()
    ce_dir = paths.workspace_root / "existing_mods" / "2829397295"
    if not (paths.ck3_install_available and paths.mpe_base_dir.is_dir() and ce_dir.is_dir()):
        return

    base_cultures = _extract_culture_keys(paths.ck3_install_dir / "game") | _extract_culture_keys(
        paths.mpe_base_dir
    )
    ce_only_cultures = _extract_culture_keys(ce_dir) - base_cultures
    assert ce_only_cultures, "Expected CE-only cultures to be detected when CE dir is present"

    cul_re = re.compile(r"^\s*culture\s*=\s*([a-z0-9_-]+)", re.M)
    bad_hits: list[str] = []

    for p in sorted((paths.mod_output_dir / "history" / "provinces").glob("*.txt")):
        for m in cul_re.finditer(p.read_text(encoding="utf-8-sig", errors="replace")):
            if m.group(1) in ce_only_cultures:
                bad_hits.append(f"{p.name}: {m.group(1)}")
                if len(bad_hits) >= 20:
                    break

    barons = paths.mod_output_dir / "history" / "characters" / "mpe867_generated_barons.txt"
    if barons.is_file():
        for m in cul_re.finditer(barons.read_text(encoding="utf-8-sig", errors="replace")):
            if m.group(1) in ce_only_cultures:
                bad_hits.append(f"mpe867_generated_barons.txt: {m.group(1)}")
                if len(bad_hits) >= 40:
                    break

    assert not bad_hits, f"Found CE-only cultures in public base mod history: {bad_hits[:20]}"

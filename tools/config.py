"""Centralized path resolution and constants for MPE 867: Baronies as Counties."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

MOD_NAME = "MPE 867: Baronies as Counties"
MOD_PREFIX = "mpe867_"
SUPPORTED_VERSION = "1.21.1"
START_DATE = "867-01-01"

TITULAR_SUPER_HEGEMONIES: frozenset[str] = frozenset(
    {
        "h_roman_empire",
        "h_roman_republic",
        "h_carolingian",
        "h_eastern_roman_empire",
        "h_dar_al_islam",
        "h_india",
    }
)

DE_JURE_TRUE_HEGEMONIES: frozenset[str] = frozenset({"h_china"})

TRUE_HEGEMONIES: frozenset[str] = TITULAR_SUPER_HEGEMONIES | DE_JURE_TRUE_HEGEMONIES

VALID_HOLDING_TYPES: frozenset[str] = frozenset(
    {
        "castle_holding",
        "city_holding",
        "church_holding",
        "tribal_holding",
        "nomad_holding",
        "herder_holding",
        "temple_citadel_holding",
        "unsettled_holding",
    }
)

MACRO_REGIONS: tuple[str, ...] = (
    "western_europe",
    "central_northern_europe",
    "mediterranean_mena",
    "eastern_europe_steppe",
    "east_se_asia",
    "india",
    "africa",
)

HISTORICAL_TYPES: frozenset[str] = frozenset(
    {
        "hegemony",
        "empire",
        "realm",
        "kingdom",
        "stem_duchy",
        "theme",
        "jiedushi",
        "pagus",
        "gau",
        "shire",
        "cantref",
        "tuath",
        "kura",
        "diocese",
        "county",
        "fortress_seat",
        "city",
        "monastery",
        "settlement",
        "hydronym",
        "topographic",
        "tribal_territory",
        "unsettled_slot",
        "opole",
        "zupa",
        "fylki",
        "kihelkond",
        "ulus",
        "dirah",
        "qabila",
        "kafu",
        "continuity_subdivision",
        "appanage",
    }
)


@dataclass(frozen=True)
class WorkspacePaths:
    """Resolved workspace and optional external reference paths."""

    workspace_root: Path
    mpe_base_dir: Path
    abac_ref_dir: Path
    k_audits_dir: Path
    provenance_dir: Path
    mod_output_dir: Path
    reports_dir: Path
    web_dir: Path
    tarraconian_hre_dir: Path
    ck3_install_dir: Path
    ck3_user_dir: Path

    @property
    def mpe_landed_titles_dir(self) -> Path:
        return self.mpe_base_dir / "common" / "landed_titles"

    @property
    def mpe_map_data_dir(self) -> Path:
        return self.mpe_base_dir / "map_data"

    @property
    def mpe_definition_csv(self) -> Path:
        return self.mpe_map_data_dir / "definition.csv"

    @property
    def mpe_default_map(self) -> Path:
        return self.mpe_map_data_dir / "default.map"

    @property
    def mpe_provinces_png(self) -> Path:
        return self.mpe_map_data_dir / "provinces.png"

    @property
    def tarraconian_anachronicity_dir(self) -> Path:
        return self.tarraconian_hre_dir / "data" / "anachronicity_audit"

    @property
    def tarraconian_replacements_dir(self) -> Path:
        return self.tarraconian_hre_dir / "data" / "natural_tribal_replacements"

    @property
    def tarraconian_available(self) -> bool:
        return self.tarraconian_anachronicity_dir.is_dir()

    @property
    def ck3_install_available(self) -> bool:
        return (self.ck3_install_dir / "game").is_dir()

    @property
    def ck3_user_available(self) -> bool:
        return self.ck3_user_dir.is_dir()


def get_paths(workspace_root: Path | str | None = None) -> WorkspacePaths:
    """Resolve all project paths with environment-variable overrides."""
    root = (
        Path(workspace_root).resolve()
        if workspace_root is not None
        else Path(__file__).resolve().parent.parent
    )

    return WorkspacePaths(
        workspace_root=root,
        mpe_base_dir=Path(
            os.environ.get("MPE867_MPE_BASE", root / "existing_mods" / "3726274827")
        ),
        abac_ref_dir=Path(
            os.environ.get("MPE867_ABAC_REF", root / "existing_mods" / "3011704665")
        ),
        k_audits_dir=Path(os.environ.get("MPE867_K_AUDITS", root / "k_audits")),
        provenance_dir=Path(
            os.environ.get("MPE867_PROVENANCE_DIR", root / "data" / "provenance")
        ),
        mod_output_dir=Path(
            os.environ.get("MPE867_MOD_DIR", root / "mod" / "mpe867")
        ),
        reports_dir=Path(os.environ.get("MPE867_REPORTS_DIR", root / "reports")),
        web_dir=Path(os.environ.get("MPE867_WEB_DIR", root / "web")),
        tarraconian_hre_dir=Path(
            os.environ.get(
                "MPE867_TARRACONIAN_DIR",
                Path.home() / "code" / "personal" / "tarraconian_hre",
            )
        ),
        ck3_install_dir=Path(
            os.environ.get(
                "MPE867_CK3_INSTALL",
                "/mnt/windows/Program Files (x86)/Steam/steamapps/common/Crusader Kings III",
            )
        ),
        ck3_user_dir=Path(
            os.environ.get(
                "MPE867_CK3_USER_DIR",
                "/mnt/windows/Users/siarg/Documents/Paradox Interactive/Crusader Kings III",
            )
        ),
    )

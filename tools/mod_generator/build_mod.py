"""Master CLI for compiling the full Milestone 3 CK3 1.21.1 mod into mod/mpe867/."""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from tools.config import get_paths
from tools.mod_generator.gen_decisions_and_effects import generate_decisions_effects_and_holy_sites
from tools.mod_generator.gen_defines_and_flavor import generate_defines_modifiers_and_flavor
from tools.mod_generator.gen_history import generate_history
from tools.mod_generator.gen_landed_titles import generate_landed_titles_and_loc
from tools.mod_generator.gen_mechanics import generate_mechanics
from tools.mod_generator.gen_regions import generate_geographical_and_island_regions


def build_mod(
    provenance_dir: Path | None = None,
    mod_dir: Path | None = None,
) -> dict[str, Any]:
    paths = get_paths()
    prov_dir = provenance_dir or paths.provenance_dir
    out_dir = mod_dir or paths.mod_output_dir

    res_titles = generate_landed_titles_and_loc(prov_dir, out_dir)
    res_hist = generate_history(prov_dir, out_dir)
    res_mech = generate_mechanics(out_dir)
    res_def = generate_defines_modifiers_and_flavor(out_dir)
    res_reg = generate_geographical_and_island_regions(prov_dir, out_dir)
    res_dec = generate_decisions_effects_and_holy_sites(prov_dir, out_dir)

    manifest = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "mod_dir": str(out_dir),
        "landed_titles_and_loc": res_titles,
        "history": res_hist,
        "mechanics": res_mech,
        "defines_modifiers_flavor": res_def,
        "geographical_and_island_regions": res_reg,
        "decisions_effects_and_holy_sites": res_dec,
    }

    report_path = paths.reports_dir / "mod_generation_manifest.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    print(json.dumps(build_mod(), indent=2))

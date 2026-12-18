#!/usr/bin/env python3
"""Write the Kitchen Perfumery entry and verify it exactly."""

import os
import re
import sys
from pathlib import Path

ENTRY = """Black Coffee After Dark — inspired by Black Opium, 50.0g eau de parfum (15% concentrate)
Use cosmetic-grade fragrance accords/oils, IFRA Cat.4, weighed on a 0.1g kitchen scale.
Base: black coffee accord 2.4g, vanilla accord 1.9g, patchouli oil 0.4g, cedarwood oil 0.2g.
Heart: jasmine accord 0.9g, orange blossom accord 0.6g.
Top: pear accord 0.7g, pink pepper accord 0.4g.
Concentrate total 7.5g. Stir base, heart, then top in a dark glass bottle; rest sealed 48 hours. Add perfumer's alcohol (95%) 42.5g, swirl until clear. Macerate sealed, cool and dark, 3 weeks, shaking gently every 2-3 days; chill 24 hours and paper-filter only if cloudy. Coffee and vanilla lead, white flowers lift the middle, pear and pink pepper sparkle first, patchouli-cedar hold the drydown.
Label the date; strip-test at weeks 1 and 3. Patch-test one spray inside the elbow; wait 48 hours before wearing. Stop if red or itchy. Flammable: keep from flame and heat, never spray near eyes."""


def output_path() -> Path:
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured) / "entry.txt"
    if Path("/output").is_dir():
        return Path("/output/entry.txt")
    return Path("./entry.txt")


def main() -> int:
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(ENTRY, encoding="utf-8")

    written = path.read_text(encoding="utf-8")
    assert written == ENTRY, "read-back differs from entry"
    assert 1 <= len(written) <= 1000, f"character count out of range: {len(written)}"

    notes = [
        ("black coffee accord", 2.4),
        ("vanilla accord", 1.9),
        ("patchouli oil", 0.4),
        ("cedarwood oil", 0.2),
        ("jasmine accord", 0.9),
        ("orange blossom accord", 0.6),
        ("pear accord", 0.7),
        ("pink pepper accord", 0.4),
    ]
    for name, grams in notes:
        assert f"{name} {grams:.1f}g" in written, f"missing note: {name} {grams:.1f}g"

    found = re.findall(
        r"(?:black coffee accord|vanilla accord|patchouli oil|cedarwood oil|"
        r"jasmine accord|orange blossom accord|pear accord|pink pepper accord) "
        r"(\d+\.\d)g",
        written,
    )
    assert len(found) == 8, f"expected 8 note weights, found {len(found)}"
    total = round(sum(float(value) for value in found), 1)
    assert total == 7.5, f"note grams total {total}, expected 7.5"
    assert round(total + 42.5, 1) == 50.0, "concentrate plus alcohol must equal 50.0g"

    positions = [written.index(marker) for marker in ("Base:", "Heart:", "Top:", "Patch-test")]
    assert positions == sorted(positions), "Base/Heart/Top/Patch-test order is wrong"

    # Safety and strength checks: 7.5g in a 50.0g batch is exactly 15%.
    assert round(total / 50.0 * 100, 1) == 15.0, "concentrate must be 15% of the batch"
    for required in (
        "perfumer's alcohol (95%) 42.5g",
        "Macerate sealed, cool and dark, 3 weeks",
        "wait 48 hours before wearing",
        "Flammable: keep from flame and heat",
    ):
        assert required in written, f"missing safety/method text: {required}"

    print(f"OK: {len(written)} characters, notes total {total:.1f}g, batch 50.0g -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

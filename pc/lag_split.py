import re
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
NY = ROOT / "split_scenario"
TEST_SCENARIOER = ["kamera_venstre", "skygge"]
SCENARIOER = ["svart_sirkel", "kamera_hoyre", "kamera_venstre",
              "kamera_rotasjon", "redusert_lys", "skygge", "normal"]
VALID_FRA_NR = 9  # bilde 009 og 010 i hver serie går til valid


def scenario_av(base):
    for s in SCENARIOER:
        if s in base:
            return s
    return "ukjent"


def serienr(base):
    m = re.search(r"_(\d{3})_jpg", base)
    return int(m.group(1)) if m else 0


def split_for(base):
    s = scenario_av(base)
    if s in TEST_SCENARIOER:
        return "test"
    if serienr(base) >= VALID_FRA_NR:
        return "valid"
    return "train"


if NY.exists():
    shutil.rmtree(NY)

sett = set()      # (split, base) som allerede er tatt med, for valid/test
antall = {}
for kilde in ["train", "valid", "test"]:
    mappe = ROOT / kilde / "images"
    if not mappe.exists():
        continue
    for bilde in sorted(mappe.glob("*.jpg")):
        base = bilde.name.split(".rf.")[0]
        split = split_for(base)
        # valid og test: bare én kopi per originalbilde (ikke augmenterte kopier)
        if split != "train":
            if (split, base) in sett:
                continue
            sett.add((split, base))
        label = ROOT / kilde / "labels" / (bilde.stem + ".txt")
        if not label.exists():
            continue
        for under in ("images", "labels"):
            (NY / split / under).mkdir(parents=True, exist_ok=True)
        shutil.copy(bilde, NY / split / "images" / bilde.name)
        shutil.copy(label, NY / split / "labels" / label.name)
        antall[(split, scenario_av(base))] = antall.get((split, scenario_av(base)), 0) + 1

gammel = yaml.safe_load((ROOT / "data.yaml").read_text())
ny = {
    "path": str(NY),
    "train": "train/images",
    "val": "valid/images",
    "test": "test/images",
    "names": gammel["names"],
}
(NY / "data.yaml").write_text(yaml.safe_dump(ny, allow_unicode=True))

for (split, s), n in sorted(antall.items()):
    print(f"{split:6s} {s:16s} {n}")
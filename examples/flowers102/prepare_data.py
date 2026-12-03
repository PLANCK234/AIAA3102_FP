"""Download Oxford Flowers102 (official splits) and write <out>/<split>/<class>/<image>.jpg folders.

    python examples/flowers102/prepare_data.py examples/flowers102/data
"""

import re
import shutil
import sys
from pathlib import Path

from torchvision.datasets import Flowers102


def main(out: Path) -> None:
    raw = out / "raw"
    for split in ("train", "val", "test"):
        ds = Flowers102(raw, split=split, download=True)
        classes = getattr(ds, "classes", None)
        for path, label in zip(ds._image_files, ds._labels):
            name = classes[label] if classes else f"class_{label:03d}"
            name = re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")  # safe folder names on every OS
            dst = out / split / name
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dst / Path(path).name)
        print(f"{split}: {len(ds)} images, {len(set(ds._labels))} classes")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "data"))

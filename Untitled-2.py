
from pathlib import Path
from collections import Counter
import yaml

DATASET = Path(
    r"C:\Users\HP\Downloads\New folder (3)\ElectroCom61 A Multiclass Dataset for Detection of Electronic Components\ElectroCom-61_v2"
)

# Read the 61 class names
with open(DATASET / "data.yaml", "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

names = config["names"]
counts = Counter()

extensions = [".jpg", ".jpeg", ".png", ".webp"]

for split in ["train", "valid", "test"]:
    label_folder = DATASET / split / "labels"
    image_folder = DATASET / split / "images"

    if not label_folder.exists() or not image_folder.exists():
        print(f"{split}: folder missing")
        continue

    label_files = list(label_folder.glob("*.txt"))
    image_count = sum(
        1 for ext in extensions for _ in image_folder.glob(f"*{ext}")
    )

    print(f"\n{split}: {image_count} images, {len(label_files)} label files")

    for label_file in label_files:
        for line in label_file.read_text().splitlines():
            parts = line.split()
            if not parts:
                continue

            class_id = int(parts[0])
            counts[(split, class_id)] += 1

print("\nCOMPONENT ANNOTATION COUNTS")

for class_id, class_name in enumerate(names):
    train = counts[("train", class_id)]
    valid = counts[("valid", class_id)]
    test = counts[("test", class_id)]

    print(f"{class_id:2} | {class_name:35} | "
          f"Train: {train:4} | Valid: {valid:4} | Test: {test:4}")

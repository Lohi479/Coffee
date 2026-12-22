from pathlib import Path
import sys

# Get the absolute path of the current file
FILE = Path(__file__).resolve()
# Get the parent directory of the current file
ROOT = FILE.parent
# Add the root path to the sys.path list if it is not already there
if ROOT not in sys.path:
    sys.path.append(str(ROOT))
# Get the relative path of the root directory with respect to the current working directory
ROOT = ROOT.relative_to(Path.cwd())

# Sources
IMAGE = "Image"

SOURCES_LIST = [IMAGE]

# Images config
IMAGES_DIR = ROOT / "../../static/images"
DEFAULT_IMAGE = IMAGES_DIR / "DB2.jpg"
DEFAULT_DETECT_IMAGE = IMAGES_DIR / "DB.jpg"


# ML Model config
MODEL_DIR = ROOT / "../../weights"

DISEASE_MODEL_SPOTS = MODEL_DIR / "spots.pt" 
DISEASE_LIGHTWEIGHT_MODEL = MODEL_DIR / "yolo12n.pt"
DISEASE_MODEL_YOLO12M = MODEL_DIR / "yolo11m96.pt" 

LEAF_MODEL = MODEL_DIR / "cleaf.pt"  # unchanged

# Canonical disease names and palette shared by model previews, dataset, and map.
DISEASE_CATALOG = (
    {"name": "Abiotic Disorder", "color": "#F59E0B", "aliases": ("abiotic",)},
    {"name": "Cercospora", "color": "#DC2626", "aliases": ("cercospora coffeicola",)},
    {
        "name": "Leaf Rust",
        "color": "#D97706",
        "aliases": ("rust", "late-stage-rust", "coffee rust", "coffee leaf rust"),
    },
    {"name": "Sooty Mold", "color": "#475569", "aliases": ("sooty mold", "sooty-mold")},
)
DISEASE_NAMES = tuple(item["name"] for item in DISEASE_CATALOG)
DISEASE_COLORS = {item["name"]: item["color"] for item in DISEASE_CATALOG}
DISEASE_NAME_LOOKUP = {
    alias.lower(): item["name"]
    for item in DISEASE_CATALOG
    for alias in (item["name"], *item["aliases"])
}
DISEASE_MODEL_CLASS_NAMES = {
    0: "Abiotic Disorder",
    1: "Cercospora",
    2: "Healthy",
    3: "Leaf Rust",
    4: "Sooty Mold",
}
DISEASE_MODEL_CLASS_COLORS = {
    class_id: tuple(
        int(color.lstrip("#")[index : index + 2], 16)
        for index in (0, 2, 4)
    )
    for class_id, name in DISEASE_MODEL_CLASS_NAMES.items()
    for color in (
        "#2E7D32" if name == "Healthy" else DISEASE_COLORS[name],
    )
}


def canonical_disease_name(name):
    """Return the canonical known disease name, or None for unknown labels."""
    return DISEASE_NAME_LOOKUP.get(str(name).strip().lower())

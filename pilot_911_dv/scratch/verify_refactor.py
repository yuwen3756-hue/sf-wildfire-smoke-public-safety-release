import sys
from pathlib import Path
import hashlib

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = PROJECT_ROOT / "pilot_911_dv" / "src"
RELEASE_SRC_DIR = PROJECT_ROOT / "pilot_911_dv" / "release_packages" / "sf_wildfire_smoke_public_safety_aqi" / "src"

modules_smoke = [
    "__init__.py",
    "exposure_bins.py",
    "panel_building.py",
    "plotting.py",
    "privacy.py",
    "regression.py",
    "socrata_client.py",
    "source_registry.py"
]

modules_class = [
    "__init__.py",
    "cad_dictionary.py",
    "first_order_taxonomy.py",
    "hybrid_classifier.py",
    "nlp_cache.py",
    "validation.py"
]

def hash_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def check_synchronicity():
    mismatches = 0
    # Check smoke_aqi
    for m in modules_smoke:
        p1 = SRC_DIR / "smoke_aqi" / m
        p2 = RELEASE_SRC_DIR / "smoke_aqi" / m
        if not p1.exists() or not p2.exists():
            print(f"[FAIL] Missing file for smoke_aqi/{m}")
            mismatches += 1
            continue
        h1, h2 = hash_file(p1), hash_file(p2)
        if h1 != h2:
            print(f"[FAIL] Hash mismatch for smoke_aqi/{m}: {h1[:8]} vs {h2[:8]}")
            mismatches += 1
        else:
            print(f"[OK] smoke_aqi/{m} is synchronized")

    # Check classification
    for m in modules_class:
        p1 = SRC_DIR / "classification" / m
        p2 = RELEASE_SRC_DIR / "classification" / m
        if not p1.exists() or not p2.exists():
            print(f"[FAIL] Missing file for classification/{m}")
            mismatches += 1
            continue
        h1, h2 = hash_file(p1), hash_file(p2)
        if h1 != h2:
            print(f"[FAIL] Hash mismatch for classification/{m}: {h1[:8]} vs {h2[:8]}")
            mismatches += 1
        else:
            print(f"[OK] classification/{m} is synchronized")
    return mismatches == 0

def check_imports():
    success = True
    print("\nTesting imports from project src/ directory...")
    proj_src_parent = str(PROJECT_ROOT / "pilot_911_dv")
    if proj_src_parent not in sys.path:
        sys.path.insert(0, proj_src_parent)
    
    # Try importing from src
    try:
        import src.smoke_aqi.regression as reg
        import src.classification.cad_dictionary as dict_clf
        print("[OK] Project level imports succeeded")
    except Exception as e:
        print(f"[FAIL] Project level import failed: {e}")
        success = False

    print("\nTesting imports from release src/ directory...")
    # Clean sys.modules cache to prevent cross-import reuse
    for key in list(sys.modules.keys()):
        if key == "src" or key.startswith("src."):
            del sys.modules[key]
            
    # Remove project path from sys.path
    if proj_src_parent in sys.path:
        sys.path.remove(proj_src_parent)
        
    # Add release package src to path
    release_pkg_path = str(PROJECT_ROOT / "pilot_911_dv" / "release_packages" / "sf_wildfire_smoke_public_safety_aqi")
    if release_pkg_path not in sys.path:
        sys.path.insert(0, release_pkg_path)
    
    try:
        import src.smoke_aqi.regression as rel_reg
        import src.classification.cad_dictionary as rel_dict
        print("[OK] Release package level imports succeeded")
    except Exception as e:
        print(f"[FAIL] Release package level import failed: {e}")
        success = False
        
    return success

if __name__ == "__main__":
    sync_ok = check_synchronicity()
    import_ok = check_imports()
    if sync_ok and import_ok:
        print("\n[ALL PASSED] Pass 2 Verification Checklist Complete & Correct!")
        sys.exit(0)
    else:
        print("\n[FAILED] Pass 2 Verification Checklist failed some checks.")
        sys.exit(1)

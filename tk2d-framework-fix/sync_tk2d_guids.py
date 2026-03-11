#!/usr/bin/env python3
"""
Sync tk2d .meta GUIDs from TK2d_Test to Solitaire project.
For each tk2d file that exists in both projects, if GUID differs:
1. Update Solitaire's .meta to use TK2d_Test's GUID
2. Replace all references to old GUID with new GUID throughout Solitaire project
"""

import re
import argparse
from pathlib import Path

# Project root = parent of this script's directory (supports tk2d-framework-fix/ layout)
SOLITAIRE_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REFERENCE = Path("/Users/max/Documents/GameProject/Unity3d/Code/TK2d_Test")
TK2DROOT = "Assets/TK2DROOT"

GUID_RE = re.compile(r"^guid:\s*([a-f0-9]{32})\s*$", re.MULTILINE | re.IGNORECASE)


def get_guid_from_meta(meta_path: Path) -> str | None:
    """Extract guid from a .meta file."""
    try:
        text = meta_path.read_text(encoding="utf-8", errors="replace")
        m = GUID_RE.search(text)
        return m.group(1).lower() if m else None
    except Exception:
        return None


def build_path_guid_map(project_root: Path, base: str) -> dict[str, str]:
    """Build mapping: relative_path -> guid for all .meta under base."""
    result = {}
    base_path = project_root / base
    if not base_path.exists():
        return result
    for meta in base_path.rglob("*.meta"):
        rel = meta.relative_to(project_root)
        rel_str = str(rel).replace("\\", "/")
        guid = get_guid_from_meta(meta)
        if guid:
            result[rel_str] = guid
    return result


def find_guid_replacements(solitaire_guids: dict, tk2d_test_guids: dict) -> dict[str, str]:
    """Return old_guid -> new_guid for files where GUIDs differ."""
    replacements = {}
    for rel_path, ref_guid in tk2d_test_guids.items():
        if rel_path in solitaire_guids:
            sol_guid = solitaire_guids[rel_path].lower()
            ref_guid_l = ref_guid.lower()
            if sol_guid != ref_guid_l:
                replacements[sol_guid] = ref_guid_l
    return replacements


def update_meta_file(meta_path: Path, new_guid: str, dry_run: bool) -> bool:
    """Update guid in .meta file."""
    try:
        text = meta_path.read_text(encoding="utf-8", errors="replace")
        new_text = GUID_RE.sub(f"guid: {new_guid}", text, count=1)
        if new_text != text:
            if dry_run:
                print(f"  [DRY-RUN] Update {meta_path.relative_to(SOLITAIRE_ROOT)}")
            else:
                meta_path.write_text(new_text, encoding="utf-8")
            return True
    except Exception as e:
        print(f"  Error updating {meta_path}: {e}")
    return False


def replace_guid_in_file(file_path: Path, old_guid: str, new_guid: str, dry_run: bool) -> int:
    """Replace old_guid with new_guid in file. Returns count of replacements."""
    try:
        text = file_path.read_text(encoding="utf-8", errors="replace")
        count = text.count(old_guid)
        if count > 0:
            new_text = text.replace(old_guid, new_guid)
            if dry_run:
                print(f"  [DRY-RUN] {file_path.relative_to(SOLITAIRE_ROOT)}: {count} replacements")
            else:
                file_path.write_text(new_text, encoding="utf-8")
            return count
    except Exception as e:
        print(f"  Error processing {file_path}: {e}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Sync tk2d GUIDs from reference project")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")
    parser.add_argument("-r", "--reference", type=str, default=str(DEFAULT_REFERENCE),
                        help=f"Reference project path (default: {DEFAULT_REFERENCE})")
    args = parser.parse_args()

    ref_root = Path(args.reference).resolve()
    if not (ref_root / TK2DROOT).exists():
        print(f"Error: Reference project must have {TK2DROOT}/ directory. Path: {ref_root}")
        return 1

    print(f"Reference project: {ref_root}")
    print("Building GUID maps...")
    sol_guids = build_path_guid_map(SOLITAIRE_ROOT, TK2DROOT)
    ref_guids = build_path_guid_map(ref_root, TK2DROOT)

    replacements = find_guid_replacements(sol_guids, ref_guids)
    print(f"\nFound {len(replacements)} GUIDs to sync (differs from reference)")

    if not replacements:
        print("No changes needed.")
        return

    if args.dry_run:
        print("\nGUID replacements (old -> new):")
        for old, new in list(replacements.items())[:20]:
            print(f"  {old} -> {new}")
        if len(replacements) > 20:
            print(f"  ... and {len(replacements) - 20} more")

    # 1. Update .meta files in TK2DROOT
    print("\n1. Updating .meta files in Assets/TK2DROOT...")
    meta_count = 0
    for rel_path, ref_guid in ref_guids.items():
        if rel_path in sol_guids and sol_guids[rel_path].lower() != ref_guid.lower():
            meta_path = SOLITAIRE_ROOT / rel_path
            if meta_path.exists():
                if update_meta_file(meta_path, ref_guid, args.dry_run):
                    meta_count += 1
    print(f"   Updated {meta_count} .meta files")

    # 2. Replace GUID references in all project files (excluding TK2DROOT .meta we just updated)
    print("\n2. Replacing GUID references...")
    total_replacements = 0
    files_to_scan = []
    for root in [SOLITAIRE_ROOT / "Assets", SOLITAIRE_ROOT / "ProjectSettings"]:
        if root.exists():
            for f in root.rglob("*"):
                if f.is_file() and f.suffix in (".meta", ".prefab", ".unity", ".asset", ".mat", ".controller", ".overrideController", ".shader", ".cginc", ".compute", ".cs"):
                    files_to_scan.append(f)

    for file_path in files_to_scan:
        for old_guid, new_guid in replacements.items():
            n = replace_guid_in_file(file_path, old_guid, new_guid, args.dry_run)
            total_replacements += n

    print(f"   Total replacements: {total_replacements}")

    print("\nDone.")
    if args.dry_run:
        print("Run without --dry-run to apply changes.")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())

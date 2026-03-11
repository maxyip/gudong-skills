#!/usr/bin/env python3
"""
Migrate tk2d files to Assets/TK2DROOT/ structure matching TK2d_Test layout.
Run from project root, or place this script in tk2d-framework-fix/ subdir.

Usage: python migrate_tk2d_to_tk2droot.py [--dry-run]
"""

import os
import shutil
import argparse
from pathlib import Path

# Project root = parent of this script's directory (supports tk2d-framework-fix/ layout)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS = PROJECT_ROOT / "Assets"
TK2DROOT = ASSETS / "TK2DROOT"

# Project-specific files that extend tk2d but should NOT be moved
EXCLUDE_FILES = {
    "BMThemeTK2DText.cs",
    "tk2dButtonExtensionsForAudioObserver.cs",
}
# Based on TK2d_Test: Camera, Runtime, Gui, Sprites, Fonts
TK2D_SCRIPT_MAP = {
    "Camera": [
        "tk2dCamera.cs", "tk2dCameraAnchor.cs", "tk2dCameraSettings.cs",
        "tk2dCameraResolutionOverride.cs",
    ],
    "Runtime": [
        "tk2dResource.cs", "tk2dSystem.cs", "tk2dUpdateManager.cs",
    ],
    "Gui": [
        "tk2dButton.cs", "tk2dProgress.cs",
    ],
    "Sprites": [
        "tk2dSprite.cs", "tk2dBaseSprite.cs", "tk2dSlicedSprite.cs",
        "tk2dSpriteAnimation.cs", "tk2dSpriteAnimator.cs", "tk2dAnimatedSprite.cs",
        "tk2dSpriteAttachPoint.cs", "tk2dSpriteCollectionData.cs", "tk2dSpriteCollection.cs",
        "tk2dSpriteFromTexture.cs", "tk2dSpriteGeomGen.cs", "tk2dSpriteCollectionSize.cs",
        "tk2dSpriteCollectionIndex.cs", "tk2dPixelPerfectHelper.cs", "tk2dTiledSprite.cs",
        "tk2dStaticSpriteBatcher.cs", "tk2dClippedSprite.cs", "tk2dSpriteProgress.cs",
        "tk2dLocaleSprite.cs", "tk2dSpriteExpand.cs", "tk2dCustomMask.cs",
        "tk2dEditorSpriteDataUnloader.cs",
    ],
    "Fonts": [
        "tk2dFontData.cs", "tk2dFont.cs", "tk2dTextMesh.cs", "tk2dTextMeshExt.cs",
        "tk2dTextGeomGen.cs", "tk2dTextWrap.cs",
    ],
    "": [  # Root of tk2d/Code
        "tk2dUtil.cs", "tk2dIndex.cs", "tk2dGenericIndexItem.cs",
    ],
}

# tk2dRuntime/* -> tk2d/Code/Runtime (SpriteCollectionGenerator, ISpriteCollectionForceBuild)
# tk2dRuntime/TileMap/* -> tk2dTileMap/Code
TK2D_RUNTIME_MAP = {
    "tk2d/Code/Runtime": ["SpriteCollectionGenerator.cs", "ISpriteCollectionForceBuild.cs"],
    "tk2dTileMap/Code": ["ColliderBuilder2D.cs", "ColliderBuilder3D.cs", "BuilderUtil.cs", "RenderMeshBuilder.cs", "Layer.cs"],
}

# tk2dUI: Scripts/tk2dUI*.cs -> tk2dUI/Code/Core or Controls
TK2DUI_SCRIPT_MAP = {
    "Core": [
        "tk2dUIManager.cs", "tk2dUITime.cs", "tk2dUIMask.cs", "tk2dUILayoutContainer.cs",
        "tk2dUITouch.cs", "tk2dUICamera.cs", "tk2dUISpriteAnimator.cs", "tk2dUILayout.cs",
        "tk2dUIAudioManager.cs", "tk2dUIItem.cs", "tk2dUILayoutContainerSizer.cs",
    ],
    "Controls": [
        "tk2dUIBaseItemControl.cs", "tk2dUIToggleControl.cs", "tk2dUIHoverItem.cs",
        "tk2dUIUpDownButton.cs", "tk2dUIDragItem.cs", "tk2dUIDropDownItem.cs",
        "tk2dUIMultiStateToggleButton.cs", "tk2dUIScrollableArea.cs", "tk2dUIDropDownMenu.cs",
        "tk2dUIToggleButton.cs", "tk2dUITweenItem.cs", "tk2dUIProgressBar.cs",
        "tk2dUITextInput.cs", "tk2dUIUpDownHoverButton.cs", "tk2dUIToggleButtonGroup.cs",
        "tk2dUISoundItem.cs", "tk2dUIScrollbar.cs", "tk2dUISpriteButton.cs", "tk2dUISound.cs",
        "tk2dUIScrollbarExt.cs", "tk2dUIScrollPage.cs", "tk2dUIScrollableAreaPager.cs",
        "tk2dUIColorUpDown.cs", "tk2dUIColorUpDownItem.cs", "tk2dUIColorUpDownMulti.cs",
        "tk2dUISlideItem.cs",
    ],
}

# tk2dTileMap: Scripts/tk2dTileMap*.cs -> tk2dTileMap/Code
TK2DTILEMAP_SCRIPTS = ["tk2dTileMap.cs", "tk2dTileMapData.cs"]


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def move_file(src: Path, dst: Path, dry_run: bool) -> bool:
    """Move file and its .meta if present. Returns True if moved."""
    if not src.exists():
        return False
    meta_src = Path(str(src) + ".meta")
    meta_dst = Path(str(dst) + ".meta") if dst.suffix else dst.with_suffix(dst.suffix + ".meta")
    if dry_run:
        print(f"  [DRY-RUN] {src.relative_to(PROJECT_ROOT)} -> {dst.relative_to(PROJECT_ROOT)}")
        if meta_src.exists():
            print(f"  [DRY-RUN] {meta_src.relative_to(PROJECT_ROOT)} -> {meta_dst.relative_to(PROJECT_ROOT)}")
        return True
    ensure_dir(dst.parent)
    try:
        shutil.move(str(src), str(dst))
    except FileNotFoundError:
        return False
    if meta_src.exists():
        try:
            shutil.move(str(meta_src), str(meta_dst))
        except FileNotFoundError:
            pass
    return True


def copy_or_move_dir(src: Path, dst: Path, dry_run: bool, move: bool = True) -> None:
    """Move/copy directory recursively with .meta files."""
    if not src.exists():
        return
    if dry_run:
        for f in src.rglob("*"):
            if f.is_file():
                rel = f.relative_to(src)
                print(f"  [DRY-RUN] {f.relative_to(PROJECT_ROOT)} -> {dst / rel}")
        return
    ensure_dir(dst)
    for item in src.iterdir():
        dest_item = dst / item.name
        if item.is_dir():
            if dest_item.exists():
                for sub in item.rglob("*"):
                    if sub.is_file():
                        dest_sub = dest_item / sub.relative_to(item)
                        ensure_dir(dest_sub.parent)
                        shutil.move(str(sub), str(dest_sub))
                        meta = Path(str(sub) + ".meta")
                        if meta.exists():
                            shutil.move(str(meta), str(dest_sub) + ".meta")
                shutil.rmtree(item)
            else:
                shutil.move(str(item), str(dest_item))
        else:
            shutil.move(str(item), str(dest_item))
            meta = Path(str(item) + ".meta")
            if meta.exists():
                shutil.move(str(meta), str(dest_item) + ".meta")


def create_directory_structure(dry_run: bool) -> None:
    """Create Assets/TK2DROOT/ directory structure."""
    dirs = [
        "tk2d/Code", "tk2d/Code/Camera", "tk2d/Code/Runtime", "tk2d/Code/Gui",
        "tk2d/Code/Sprites", "tk2d/Code/Fonts",
        "tk2d/Editor", "tk2d/Shaders", "tk2d/Resources",
        "tk2dUI/Code", "tk2dUI/Code/Core", "tk2dUI/Code/Controls",
        "tk2dUI/Editor",
        "tk2dTileMap/Code", "tk2dTileMap/Editor",
    ]
    for d in dirs:
        path = TK2DROOT / d
        if dry_run:
            print(f"  [DRY-RUN] mkdir -p {path.relative_to(PROJECT_ROOT)}")
        else:
            ensure_dir(path)


def migrate_scripts(dry_run: bool) -> int:
    """Move .cs files from Assets/Scripts to TK2DROOT. Returns count."""
    scripts_dir = ASSETS / "Scripts"
    count = 0

    # Build reverse map for tk2d
    tk2d_dest = {}
    for subdir, files in TK2D_SCRIPT_MAP.items():
        for f in files:
            tk2d_dest[f] = TK2DROOT / "tk2d" / "Code" / (subdir or ".") if subdir else TK2DROOT / "tk2d" / "Code"

    # tk2d core scripts
    for subdir, files in TK2D_SCRIPT_MAP.items():
        dest_base = TK2DROOT / "tk2d" / "Code" / subdir if subdir else TK2DROOT / "tk2d" / "Code"
        for fname in files:
            src = scripts_dir / fname
            if src.exists() and fname not in EXCLUDE_FILES:
                dst = dest_base / fname
                if move_file(src, dst, dry_run):
                    count += 1

    # tk2dRuntime
    runtime_dir = scripts_dir / "tk2dRuntime"
    if runtime_dir.exists():
        for fname in TK2D_RUNTIME_MAP.get("tk2d/Code/Runtime", []):
            src = runtime_dir / fname
            if src.exists():
                dst = TK2DROOT / "tk2d" / "Code" / "Runtime" / fname
                if move_file(src, dst, dry_run):
                    count += 1
        tilemap_dir = runtime_dir / "TileMap"
        if tilemap_dir.exists():
            for fname in TK2D_RUNTIME_MAP.get("tk2dTileMap/Code", []):
                src = tilemap_dir / fname
                if src.exists():
                    dst = TK2DROOT / "tk2dTileMap" / "Code" / fname
                    if move_file(src, dst, dry_run):
                        count += 1
        # Remove empty tk2dRuntime dirs
        if not dry_run and runtime_dir.exists():
            try:
                if not any(runtime_dir.rglob("*")):
                    shutil.rmtree(runtime_dir)
            except OSError:
                pass

    # tk2dUI scripts
    for subdir, files in TK2DUI_SCRIPT_MAP.items():
        dest_base = TK2DROOT / "tk2dUI" / "Code" / subdir
        for fname in files:
            src = scripts_dir / fname
            if src.exists() and fname not in EXCLUDE_FILES:
                dst = dest_base / fname
                if move_file(src, dst, dry_run):
                    count += 1

    # tk2dTileMap scripts (root level)
    for fname in TK2DTILEMAP_SCRIPTS:
        src = scripts_dir / fname
        if src.exists():
            dst = TK2DROOT / "tk2dTileMap" / "Code" / fname
            if move_file(src, dst, dry_run):
                count += 1

    # Catch-all: any remaining tk2d*.cs, tk2dUI*.cs, tk2dTileMap*.cs in Scripts
    for f in scripts_dir.glob("*.cs"):
        if f.name in EXCLUDE_FILES:
            continue
        if f.name.startswith("tk2d") and f.name not in [x for files in TK2D_SCRIPT_MAP.values() for x in files] and f.name not in TK2DTILEMAP_SCRIPTS:
            if f.name.startswith("tk2dUI"):
                # Put in Controls if not already placed
                placed = any(f.name in files for files in TK2DUI_SCRIPT_MAP.values())
                if not placed:
                    dst = TK2DROOT / "tk2dUI" / "Code" / "Controls" / f.name
                    if move_file(f, dst, dry_run):
                        count += 1
            elif f.name.startswith("tk2dTileMap"):
                if f.name not in TK2DTILEMAP_SCRIPTS:
                    dst = TK2DROOT / "tk2dTileMap" / "Code" / f.name
                    if move_file(f, dst, dry_run):
                        count += 1
            else:
                # tk2d core - put in Sprites as default (most common)
                placed = any(f.name in files for files in TK2D_SCRIPT_MAP.values())
                if not placed:
                    dst = TK2DROOT / "tk2d" / "Code" / "Sprites" / f.name
                    if move_file(f, dst, dry_run):
                        count += 1

    return count


def migrate_editor(dry_run: bool) -> int:
    """Move Editor/tk2d, Editor/tk2dUI, Editor/tk2dTileMap to TK2DROOT. Returns count."""
    editor_dir = ASSETS / "Editor"
    count = 0

    for sub in ["tk2d", "tk2dUI", "tk2dTileMap"]:
        src = editor_dir / sub
        if src.exists():
            dest_base = "tk2d" if sub == "tk2d" else sub
            dst = TK2DROOT / dest_base / "Editor"
            if dry_run:
                for f in src.rglob("*"):
                    if f.is_file():
                        rel = f.relative_to(src)
                        print(f"  [DRY-RUN] {f.relative_to(PROJECT_ROOT)} -> {dst / rel}")
                count += len(list(src.rglob("*")))
            else:
                # Move preserving structure
                for item in src.iterdir():
                    dest_item = dst / item.name
                    if item.is_dir():
                        if dest_item.exists():
                            for subitem in item.rglob("*"):
                                if subitem.is_file():
                                    rel = subitem.relative_to(item)
                                    d = dest_item / rel
                                    ensure_dir(d.parent)
                                    if subitem.exists():
                                        try:
                                            shutil.move(str(subitem), str(d))
                                        except FileNotFoundError:
                                            pass
                                    ms = Path(str(subitem) + ".meta")
                                    if ms.exists():
                                        try:
                                            shutil.move(str(ms), str(d) + ".meta")
                                        except FileNotFoundError:
                                            pass
                            try:
                                shutil.rmtree(item)
                            except OSError:
                                pass
                        else:
                            shutil.move(str(item), str(dest_item))
                            # Move dir .meta if exists
                            ms = Path(str(item) + ".meta")
                            if ms.exists():
                                shutil.move(str(ms), str(dest_item) + ".meta")
                    else:
                        ensure_dir(dst)
                        if item.exists():
                            try:
                                shutil.move(str(item), str(dest_item))
                            except FileNotFoundError:
                                pass
                        ms = Path(str(item) + ".meta")
                        if ms.exists():
                            try:
                                shutil.move(str(ms), str(dest_item) + ".meta")
                            except FileNotFoundError:
                                pass
                    count += 1
                # Remove empty source dir
                try:
                    if src.exists() and not any(src.iterdir()):
                        src.rmdir()
                except OSError:
                    pass

    return count


def migrate_shaders(dry_run: bool) -> int:
    """Move tk2d shaders from Assets/Shaders to TK2DROOT/tk2d/Shaders."""
    shaders_dir = ASSETS / "Shaders"
    dst_shaders = TK2DROOT / "tk2d" / "Shaders"
    count = 0

    # tk2d*.shader in Shaders root
    for f in shaders_dir.glob("tk2d*.shader"):
        dst = dst_shaders / f.name
        if move_file(f, dst, dry_run):
            count += 1

    # Shaders/tk2d/ subdir (e.g. BlendVertexColor.shader)
    tk2d_shaders = shaders_dir / "tk2d"
    if tk2d_shaders.exists():
        for f in tk2d_shaders.iterdir():
            if f.is_file() and (f.suffix == ".shader" or f.name.endswith(".shader")):
                dst = dst_shaders / f.name
                if move_file(f, dst, dry_run):
                    count += 1
        # Move .meta for tk2d dir if it's empty
        if not dry_run and tk2d_shaders.exists():
            try:
                if not any(tk2d_shaders.iterdir()):
                    tk2d_shaders.rmdir()
                    meta = Path(str(tk2d_shaders) + ".meta")
                    if meta.exists():
                        meta.unlink()
            except OSError:
                pass

    # Editor/tk2d/EditorUtility.shader -> tk2d/Editor/
    editor_shader = ASSETS / "Editor" / "tk2d" / "EditorUtility.shader"
    if editor_shader.exists():
        dst = TK2DROOT / "tk2d" / "Editor" / "EditorUtility.shader"
        if move_file(editor_shader, dst, dry_run):
            count += 1

    return count


def migrate_resources(dry_run: bool) -> int:
    """Move Assets/Resources/tk2d/ to TK2DROOT/tk2d/Resources/tk2d/.

    Preserves Resources.Load("tk2d/tk2dSystem") path since Unity's Resources
    folder is tk2d/Resources/, and we keep the tk2d/ subdir for the load path.
    """
    src = ASSETS / "Resources" / "tk2d"
    dst = TK2DROOT / "tk2d" / "Resources" / "tk2d"
    if not src.exists():
        return 0
    count = 0
    if dry_run:
        for f in src.rglob("*"):
            if f.is_file():
                rel = f.relative_to(src)
                print(f"  [DRY-RUN] {f.relative_to(PROJECT_ROOT)} -> {dst / rel}")
                count += 1
    else:
        ensure_dir(dst)
        for item in src.iterdir():
            if item.name.endswith(".meta"):
                continue
            dest_item = dst / item.name
            if item.is_dir():
                if dest_item.exists():
                    for sub in item.rglob("*"):
                        if sub.is_file() and not sub.name.endswith(".meta"):
                            d = dest_item / sub.relative_to(item)
                            ensure_dir(d.parent)
                            if sub.exists():
                                try:
                                    shutil.move(str(sub), str(d))
                                except FileNotFoundError:
                                    pass
                            ms = Path(str(sub) + ".meta")
                            if ms.exists():
                                try:
                                    shutil.move(str(ms), str(d) + ".meta")
                                except FileNotFoundError:
                                    pass
                    try:
                        shutil.rmtree(item)
                    except OSError:
                        pass
                else:
                    try:
                        shutil.move(str(item), str(dest_item))
                    except FileNotFoundError:
                        pass
                    ms = Path(str(item) + ".meta")
                    if ms.exists():
                        try:
                            shutil.move(str(ms), str(dest_item) + ".meta")
                        except FileNotFoundError:
                            pass
            else:
                if item.exists():
                    try:
                        shutil.move(str(item), str(dest_item))
                    except FileNotFoundError:
                        pass
                ms = Path(str(item) + ".meta")
                if ms.exists():
                    try:
                        shutil.move(str(ms), str(dest_item) + ".meta")
                    except FileNotFoundError:
                        pass
            count += 1
        try:
            if src.exists() and not any(src.iterdir()):
                src.rmdir()
        except OSError:
            pass
    return count


def migrate_editor_resources(dry_run: bool) -> int:
    """Editor/tk2d/Resources/tk2dSkin moves with Editor/tk2d -> tk2d/Editor/Resources/."""
    # This is handled by migrate_editor since we move the whole Editor/tk2d tree
    return 0


def main():
    parser = argparse.ArgumentParser(description="Migrate tk2d files to TK2DROOT structure")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done without moving")
    args = parser.parse_args()

    print("TK2D Migration to Assets/TK2DROOT/")
    print("=" * 50)
    if args.dry_run:
        print("DRY RUN - no files will be moved\n")

    create_directory_structure(args.dry_run)
    print("\n1. Migrating Scripts...")
    c1 = migrate_scripts(args.dry_run)
    print(f"   Moved {c1} script files")

    print("\n2. Migrating Editor scripts...")
    c2 = migrate_editor(args.dry_run)
    print(f"   Moved {c2} editor items")

    print("\n3. Migrating Shaders...")
    c3 = migrate_shaders(args.dry_run)
    print(f"   Moved {c3} shader files")

    print("\n4. Migrating Resources (Assets/Resources/tk2d)...")
    c4 = migrate_resources(args.dry_run)
    print(f"   Moved {c4} resource items")

    print("\n" + "=" * 50)
    print(f"Done. Total: scripts={c1}, editor={c2}, shaders={c3}, resources={c4}")
    if args.dry_run:
        print("\nRun without --dry-run to perform the migration.")


if __name__ == "__main__":
    main()

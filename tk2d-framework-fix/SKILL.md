---
name: tk2d-framework-fix
description: >-
  Fix and align tk2d (2D Toolkit) framework in Unity projects. Migrates tk2d
  files to Assets/TK2DROOT/, syncs GUIDs with reference project, fixes API
  mismatches. Use when fixing tk2d, migrating tk2d, resolving tk2d compile
  errors, or aligning tk2d with TK2d_Test.
---

# tk2d Framework Fix

## When to Use

- User asks to fix tk2d, migrate tk2d, or resolve tk2d compile errors
- Project has tk2d scattered in Assets/Scripts and needs reorganization
- GUIDs need to match a reference project (e.g. TK2d_Test)

## Workflow

**Prerequisite**: Close Unity before running migration scripts.

### Reference Project (可选指定)

参考项目需包含 `Assets/TK2DROOT/`。默认：`/Users/max/Documents/GameProject/Unity3d/Code/TK2d_Test`。

```bash
# 指定参考项目
python3 sync_tk2d_guids.py -r /path/to/reference_project
./merge_tk2d.sh /path/to/reference_project
./run_tk2d_fix_all.sh -r /path/to/reference_project
```

### Step 1: Merge (Optional)

If tk2d needs to be merged from a reference project:

```bash
./merge_tk2d.sh [REFERENCE_PROJECT_PATH]
```

### Step 2: Migrate to TK2DROOT

```bash
python3 migrate_tk2d_to_tk2droot.py --dry-run  # preview
python3 migrate_tk2d_to_tk2droot.py             # execute
```

Moves tk2d/tk2dUI/tk2dTileMap from Scripts/Editor/Shaders into `Assets/TK2DROOT/`.

### Step 3: Sync GUIDs

```bash
python3 sync_tk2d_guids.py --dry-run                    # preview (default reference)
python3 sync_tk2d_guids.py -r /path/to/reference_project # specify reference
python3 sync_tk2d_guids.py                               # execute
```

Aligns .meta GUIDs with reference project and updates all references in .prefab, .unity, .asset.

### One-Liner

```bash
./run_tk2d_fix_all.sh                    # migrate + sync (default reference)
./run_tk2d_fix_all.sh --dry-run          # preview
./run_tk2d_fix_all.sh -r /path/to/ref    # specify reference
```

## API Fixes (Manual)

If compile errors remain after migration:

| Error | Fix |
|-------|-----|
| `spriteName` not found | Replace with `SetSprite("name")` |
| `CalculateContentAndVisibleLength` missing | Add method to `tk2dUIScrollableArea` that measures content, applies offsets to ContentLength/VisibleAreaLength |
| `AutoScaleMode.Fill` missing | Add `Fill` to enum in `tk2dCameraResolutionOverride` |
| `tk2dEditorSpriteDataUnloader` not found | Add `tk2dEditorSpriteDataUnloader.cs` (wrap in `#if UNITY_EDITOR`) or guard calls with `#if UNITY_EDITOR` |
| `rawPercent` not found | Add `protected float rawPercent` to `tk2dUIScrollbar`, set in `Value`/`SetScrollPercentWithoutEvent` before clamping |

## Scripts Location

All scripts in project root:

- `merge_tk2d.sh` – merge from reference
- `migrate_tk2d_to_tk2droot.py` – migrate to TK2DROOT
- `sync_tk2d_guids.py` – sync GUIDs
- `run_tk2d_fix_all.sh` – run migrate + sync

## Screen Adapt (tk2d 未与屏幕适配)

- Add `tk2dScreenAdapter` to camera with tk2dCamera; it sets nativeResolution on start and on resolution change
- Check tk2dCamera Inspector: **Resolution Override** → AutoScaleMode (FitVisible/Fill/StretchToFit)
- `OrientationObserver` now updates tk2d nativeResolution when orientation changes (Awake + Update enabled)

## Reference

- Full process doc: `docs/tk2d-framework-fix-process.md`
- Reference project path: run with `-r /path` to specify; default `/Users/max/Documents/GameProject/Unity3d/Code/TK2d_Test`

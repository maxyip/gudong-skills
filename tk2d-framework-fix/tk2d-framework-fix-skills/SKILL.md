---
name: tk2d-framework-fix
description: >-
  Fix and align tk2d (2D Toolkit) framework in Unity projects. Use when
  restoring tk2d framework, migrating tk2d to TK2DROOT, syncing GUIDs, or
  resolving tk2d compile/screen adapt issues.
---

# tk2d Framework Fix

## When to Use

- 恢复 tk2d 框架、迁移 tk2d、解决 tk2d 编译错误
- Project has tk2d scattered in Assets/Scripts and needs reorganization
- GUIDs need to match a reference project (e.g. TK2d_Test)

## 恢复 tk2d 框架（推荐）

**位置**：`tk2d-framework-fix/` 目录（可复制到其他项目）

**前置**：关闭 Unity。

```bash
cd tk2d-framework-fix
./run_tk2d_fix_all.sh                    # 一键迁移 + GUID 同步
./run_tk2d_fix_all.sh -r /path/to/ref    # 指定参考项目
```

然后：打开 Unity 验证；主相机添加 `tk2dScreenAdapter`；有编译错误按 API Fixes 处理。

## 分步执行

```bash
cd tk2d-framework-fix
./merge_tk2d.sh [REF_PATH]               # 1. 合并（可选）
python3 migrate_tk2d_to_tk2droot.py      # 2. 迁移
python3 sync_tk2d_guids.py -r /path/to/ref  # 3. 同步 GUID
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

All in `tk2d-framework-fix/` (copyable to other projects):

- `merge_tk2d.sh` – merge from reference
- `migrate_tk2d_to_tk2droot.py` – migrate to TK2DROOT
- `sync_tk2d_guids.py` – sync GUIDs
- `run_tk2d_fix_all.sh` – run migrate + sync
- `README.md` – 完整流程

## Screen Adapt (tk2d 未与屏幕适配)

- Add `tk2dScreenAdapter` to camera with tk2dCamera
- Check tk2dCamera Inspector: **Resolution Override** → AutoScaleMode (FitVisible 避免拉伸)
- `OrientationObserver` updates nativeResolution when orientation changes
- **界面拉伸**：当 resolutionOverride 为空时，已内置 FitVisible 逻辑，无需额外配置

## Reference

- 完整流程：`tk2d-framework-fix/README.md`
- 参考项目：`-r /path` 指定，默认 `TK2d_Test`

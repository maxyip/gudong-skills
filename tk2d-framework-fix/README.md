# tk2d 框架修复

将 Unity 项目中的 tk2d 框架与 TK2d_Test 对齐的完整操作步骤及脚本。

**本目录可复制到其他 Unity 项目使用**：将整个 `tk2d-framework-fix/` 文件夹放入项目根目录，在目录内执行 `./run_tk2d_fix_all.sh` 即可。

---

## 一、恢复 tk2d 框架（推荐流程）

**前置**：关闭 Unity。

| 步骤 | 命令 | 说明 |
|------|------|------|
| 1 | `./run_tk2d_fix_all.sh` | 一键迁移 + GUID 同步（若已迁移则仅同步 GUID） |
| 2 | 打开 Unity 验证 | 检查编译、引用、运行 |
| 3 | 按需 | 主相机添加 `tk2dScreenAdapter`；有编译错误则按「四、API 差异修复」处理 |

**指定参考项目**：`./run_tk2d_fix_all.sh -r /path/to/TK2d_Test`

---

## 二、流程概览（分步）

```
1. merge_tk2d.sh           → 从 TK2d_Test 合并 tk2d 代码（可选）
2. migrate_tk2d_to_tk2droot.py  → 将 tk2d 文件迁移到 Assets/TK2DROOT/
3. sync_tk2d_guids.py      → 同步 GUID，与 TK2d_Test 保持一致
4. 手动修复 API 差异       → 解决编译错误
```

---

## 三、脚本说明

### 1. `merge_tk2d.sh`

从参考项目合并 tk2d 代码到当前项目（保留当前项目的 .meta）。

```bash
./merge_tk2d.sh [REFERENCE_PROJECT_PATH]
```

### 2. `migrate_tk2d_to_tk2droot.py`

将 tk2d 相关文件迁移到 `Assets/TK2DROOT/`。

```bash
python3 migrate_tk2d_to_tk2droot.py --dry-run  # 预览
python3 migrate_tk2d_to_tk2droot.py             # 执行
```

### 3. `sync_tk2d_guids.py`

将当前项目中 tk2d 相关 .meta 的 GUID 与参考项目对齐。

```bash
python3 sync_tk2d_guids.py --dry-run   # 预览
python3 sync_tk2d_guids.py -r /path/to/ref  # 指定参考项目
python3 sync_tk2d_guids.py             # 执行
```

---

## 四、API 差异修复（手动）

| 错误 | 修改方式 |
|------|----------|
| `spriteName` 不存在 | 改为 `SetSprite("spriteName")` |
| `CalculateContentAndVisibleLength` 不存在 | 在 `tk2dUIScrollableArea` 中实现该方法 |
| `AutoScaleMode.Fill` 不存在 | 在 `tk2dCameraResolutionOverride` 枚举中增加 `Fill` |
| `tk2dEditorSpriteDataUnloader` 未找到 | 添加该脚本或使用 `#if UNITY_EDITOR` 包裹 |
| `rawPercent` 不存在 | 在 `tk2dUIScrollbar` 中增加 `protected float rawPercent` |

---

## 五、tk2d 屏幕适配

- **tk2dCamera Inspector**：Native Resolution 与设计分辨率一致；AutoScaleMode 选 FitVisible 避免拉伸
- **tk2dScreenAdapter**：挂到带 tk2dCamera 的 GameObject 上
- **OrientationObserver**：方向变化时更新 nativeResolution
- **界面拉伸**：当 resolutionOverride 为空时，已内置 FitVisible 逻辑

---

## 六、参考项目

- 默认路径：`/Users/max/Documents/GameProject/Unity3d/Code/TK2d_Test`
- 参考项目需包含 `Assets/TK2DROOT/` 目录
- 可通过 `-r` / `--reference` 指定

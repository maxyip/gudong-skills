#!/bin/bash
# tk2d 框架修复 - 完整流程
# 用法: ./run_tk2d_fix_all.sh [--dry-run] [-r REFERENCE_PATH]
#   -r, --reference: 参考项目路径（含 Assets/TK2DROOT），默认 TK2d_Test
# 注意: 执行前请关闭 Unity
# 本脚本位于 tk2d-framework-fix/ 目录，自动定位项目根目录

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

DRY_RUN=""
SYNC_ARGS=()
while [[ $# -gt 0 ]]; do
  case $1 in
    --dry-run) DRY_RUN="--dry-run"; SYNC_ARGS+=("--dry-run"); shift ;;
    -r|--reference) SYNC_ARGS+=("--reference" "$2"); shift 2 ;;
    *) shift ;;
  esac
done

echo "=========================================="
echo "  tk2d 框架修复 - 完整流程"
echo "  项目根目录: $PROJECT_ROOT"
echo "=========================================="
echo ""

# Step 1: 迁移到 TK2DROOT（若 Scripts 中仍有 tk2d 文件）
NEED_MIGRATE=0
[ -f "Assets/Scripts/tk2dBaseSprite.cs" ] && NEED_MIGRATE=1
[ -f "Assets/Scripts/tk2dUIManager.cs" ] && NEED_MIGRATE=1
if [ "$NEED_MIGRATE" = "1" ]; then
    echo ">>> Step 1: 迁移 tk2d 到 Assets/TK2DROOT/"
    python3 "$SCRIPT_DIR/migrate_tk2d_to_tk2droot.py" $DRY_RUN
    echo ""
else
    echo ">>> Step 1: 已迁移，跳过"
    echo ""
fi

# Step 2: 同步 GUID
echo ">>> Step 2: 同步 tk2d GUID 与参考项目"
python3 "$SCRIPT_DIR/sync_tk2d_guids.py" "${SYNC_ARGS[@]}"

echo ""
echo "=========================================="
echo "  完成。请在 Unity 中打开项目验证。"
echo "=========================================="

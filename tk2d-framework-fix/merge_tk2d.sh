#!/bin/bash
# Merge complete tk2d from reference project into current project
# Usage: ./merge_tk2d.sh [REFERENCE_PROJECT_PATH]
#   REFERENCE_PROJECT_PATH: path to project with Assets/TK2DROOT (default: TK2d_Test)
# - For existing files: update content, PRESERVE current project's .meta (never overwrite)
# - For new files (Editor, etc): copy with .meta from reference

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
REF="${1:-/Users/max/Documents/GameProject/Unity3d/Code/TK2d_Test}"
SRC="$(cd "$REF" 2>/dev/null && pwd)/Assets/TK2DROOT"
DST="$PROJECT_ROOT/Assets"

if [ ! -d "$SRC" ]; then
  echo "Error: Reference project must have Assets/TK2DROOT. Path: $REF"
  exit 1
fi
echo "Reference: $REF"

echo "=== Step 1: Update existing runtime .cs files (preserve .meta) ==="
# TileMap: TK2d_Test uses different filenames - explicit mapping
cp "$SRC/tk2dTileMap/Code/tk2dTileMapBuilderUtil.cs" "$DST/Scripts/tk2dRuntime/TileMap/BuilderUtil.cs" 2>/dev/null && echo "  Updated: BuilderUtil.cs" || true
cp "$SRC/tk2dTileMap/Code/tk2dTileMapColliderBuilder2D.cs" "$DST/Scripts/tk2dRuntime/TileMap/ColliderBuilder2D.cs" 2>/dev/null && echo "  Updated: ColliderBuilder2D.cs" || true
cp "$SRC/tk2dTileMap/Code/tk2dTileMapColliderBuilder.cs" "$DST/Scripts/tk2dRuntime/TileMap/ColliderBuilder3D.cs" 2>/dev/null && echo "  Updated: ColliderBuilder3D.cs" || true
cp "$SRC/tk2dTileMap/Code/tk2dTileMapMeshBuilder.cs" "$DST/Scripts/tk2dRuntime/TileMap/RenderMeshBuilder.cs" 2>/dev/null && echo "  Updated: RenderMeshBuilder.cs" || true
cp "$SRC/tk2dTileMap/Code/tk2dTileMapChunks.cs" "$DST/Scripts/tk2dRuntime/TileMap/Layer.cs" 2>/dev/null && echo "  Updated: Layer.cs" || true
cp "$SRC/tk2dTileMap/Code/tk2dTileMap.cs" "$DST/Scripts/tk2dTileMap.cs" 2>/dev/null && echo "  Updated: tk2dTileMap.cs" || true
cp "$SRC/tk2dTileMap/Code/tk2dTileMapData.cs" "$DST/Scripts/tk2dTileMapData.cs" 2>/dev/null && echo "  Updated: tk2dTileMapData.cs" || true

# All other .cs from tk2d and tk2dUI: match by filename
find "$SRC/tk2d" "$SRC/tk2dUI" -name "*.cs" -type f ! -path "*Editor*" | while read src_file; do
  fname=$(basename "$src_file")
  dst_file=$(find "$DST" -name "$fname" -type f \( -path "*Scripts*" -o -path "*tk2dRuntime*" \) 2>/dev/null | head -1)
  if [ -n "$dst_file" ]; then
    cp "$src_file" "$dst_file"
    echo "  Updated: $dst_file"
  fi
done

echo ""
echo "=== Step 2: Update Shaders (preserve .meta for existing) ==="
find "$SRC" -name "*.shader" -type f | while read src_file; do
  fname=$(basename "$src_file")
  dst_file=$(find "$DST" -name "$fname" -type f 2>/dev/null | head -1)
  if [ -n "$dst_file" ]; then
    cp "$src_file" "$dst_file"
    echo "  Updated: $dst_file"
  else
    # New shader - copy to Shaders/
    mkdir -p "$DST/Shaders"
    cp "$src_file" "$DST/Shaders/"
    [ -f "$src_file.meta" ] && cp "$src_file.meta" "$DST/Shaders/"
    echo "  Added: Shaders/$fname"
  fi
done

echo ""
echo "=== Step 3: Copy Editor scripts (Unity requires folder named Editor) ==="
# Editor scripts must be in a folder named "Editor" for Unity to compile them
mkdir -p "$DST/Editor/tk2d"
mkdir -p "$DST/Editor/tk2dTileMap"
mkdir -p "$DST/Editor/tk2dUI"
rsync -a "$SRC/tk2d/Editor/" "$DST/Editor/tk2d/"
rsync -a "$SRC/tk2dTileMap/Editor/" "$DST/Editor/tk2dTileMap/"
rsync -a "$SRC/tk2dUI/Editor/" "$DST/Editor/tk2dUI/"
echo "  Copied Editor: tk2d, tk2dTileMap, tk2dUI -> Assets/Editor/"

echo ""
echo "=== Step 4: Editor Resources (skins) are in Editor/tk2d/Resources ==="

echo ""
echo "=== Step 5: Copy any missing tk2d Resources ==="
# tk2d Shaders/resources/ - shaders in subdir
if [ -d "$SRC/tk2d/Shaders/resources" ]; then
  mkdir -p "$DST/Shaders/tk2d"
  rsync -a "$SRC/tk2d/Shaders/resources/" "$DST/Shaders/tk2d/" 2>/dev/null || true
fi

echo ""
echo "=== Done. Preserved all existing .meta files. ==="

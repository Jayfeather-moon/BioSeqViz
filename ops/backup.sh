#!/usr/bin/env bash
# BioSeqViz SQLite 每日在线备份脚本（由 cron 调用）
# 使用 Python sqlite3 的 backup API 保证一致性；gzip 压缩；保留最近 7 份
# 可选：配置 OSS_BUCKET 且安装 ossutil 后自动上传至 OSS
set -eu

DB_PATH="${BIOSEQVIZ_DB:-/var/lib/bioseqviz/bioseqviz.db}"
BACKUP_DIR="${BIOSEQVIZ_BACKUP_DIR:-/var/backups/bioseqviz}"
LOG_DIR="${BIOSEQVIZ_LOG_DIR:-/var/log/bioseqviz}"
KEEP_DAYS="${BIOSEQVIZ_BACKUP_KEEP:-7}"
STAMP="$(date +%Y%m%d_%H%M%S)"
TARGET="${BACKUP_DIR}/bioseqviz_${STAMP}.db.gz"
LOG_FILE="${LOG_DIR}/backup.log"

mkdir -p "$BACKUP_DIR" "$LOG_DIR"
log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$LOG_FILE"; }

if [ ! -f "$DB_PATH" ]; then
  log "ERROR: 数据库不存在 $DB_PATH"
  exit 1
fi

TMP_DB="${BACKUP_DIR}/.bioseqviz_${STAMP}.db"
python3 - "$DB_PATH" "$TMP_DB" <<'PY'
import sqlite3
import sys
src = sqlite3.connect("file:" + sys.argv[1] + "?mode=ro", uri=True)
dst = sqlite3.connect(sys.argv[2])
with dst:
    src.backup(dst)
dst.close()
src.close()
PY
gzip -f "$TMP_DB"
mv "${TMP_DB}.gz" "$TARGET"
chmod 600 "$TARGET"
SIZE="$(stat -c %s "$TARGET")"
log "OK: 备份完成 $TARGET (${SIZE} bytes)"

# 清理过期备份
find "$BACKUP_DIR" -maxdepth 1 -name 'bioseqviz_*.db.gz' -mtime "+${KEEP_DAYS}" -delete

# 可选 OSS 异地备份
if [ -n "${OSS_BUCKET:-}" ] && command -v ossutil >/dev/null 2>&1; then
  if ossutil cp -f "$TARGET" "oss://${OSS_BUCKET}/bioseqviz/$(basename "$TARGET")"; then
    log "OK: 已上传 OSS oss://${OSS_BUCKET}/bioseqviz/$(basename "$TARGET")"
  else
    log "WARN: OSS 上传失败，本地备份仍保留"
  fi
fi

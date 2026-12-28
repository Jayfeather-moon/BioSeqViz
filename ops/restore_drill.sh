#!/usr/bin/env bash
# BioSeqViz 备份恢复演练脚本：取最新备份还原至临时库，逐表比对行数并留存证据
set -eu

DB_PATH="${BIOSEQVIZ_DB:-/var/lib/bioseqviz/bioseqviz.db}"
BACKUP_DIR="${BIOSEQVIZ_BACKUP_DIR:-/var/backups/bioseqviz}"
LOG_DIR="${BIOSEQVIZ_LOG_DIR:-/var/log/bioseqviz}"
DRILL_LOG="${LOG_DIR}/recovery-drill.log"
LATEST="$(ls -1t "${BACKUP_DIR}"/bioseqviz_*.db.gz 2>/dev/null | head -1 || true)"

mkdir -p "$LOG_DIR"
log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" >> "$DRILL_LOG"; }

if [ -z "$LATEST" ]; then
  log "FAIL: 未找到备份文件"
  exit 1
fi

TMP_DB="$(mktemp /tmp/bioseqviz_drill_XXXXXX.db)"
trap 'rm -f "$TMP_DB"' EXIT
gzip -dc "$LATEST" > "$TMP_DB"

log "=== 恢复演练开始 ==="
log "源库: $DB_PATH"
log "备份: $LATEST"
python3 - "$DB_PATH" "$TMP_DB" "$LATEST" >> "$DRILL_LOG" <<'PY'
import hashlib
import sqlite3
import sys

prod, restored, backup = sys.argv[1], sys.argv[2], sys.argv[3]
a = sqlite3.connect(prod)
b = sqlite3.connect(restored)
sql = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
tables = [r[0] for r in a.execute(sql)]
restored_tables = [r[0] for r in b.execute(sql)]
ok = tables == restored_tables
print("表数量: 生产库=%d 恢复库=%d [%s]" % (len(tables), len(restored_tables), "PASS" if ok else "FAIL"))
for t in tables:
    if t not in restored_tables:
        ok = False
        print("  %s: 恢复库缺失 [FAIL]" % t)
        continue
    ca = a.execute("SELECT COUNT(*) FROM '%s'" % t).fetchone()[0]
    cb = b.execute("SELECT COUNT(*) FROM '%s'" % t).fetchone()[0]
    if ca != cb:
        ok = False
    print("  %s: 生产=%d 恢复=%d [%s]" % (t, ca, cb, "PASS" if ca == cb else "FAIL"))
with open(backup, "rb") as f:
    print("备份 SHA256: " + hashlib.sha256(f.read()).hexdigest())
print("演练结论: " + ("PASS - 备份可完整恢复" if ok else "FAIL - 结构或行数不一致"))
a.close()
b.close()
sys.exit(0 if ok else 1)
PY
STATUS=$?
log "=== 恢复演练结束 (exit=$STATUS) ==="
exit "$STATUS"

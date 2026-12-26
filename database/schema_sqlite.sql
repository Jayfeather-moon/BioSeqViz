-- BioSeqViz 本地开发 SQLite 结构（字段与 schema_mysql.sql 保持一致）
-- 生产环境统一使用 MySQL 8.0；此文件仅用于无 MySQL 时的本地联调与演示
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sys_user (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    salt          TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'researcher',
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sequence (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    accession   TEXT    NOT NULL UNIQUE,
    gene_name   TEXT    NOT NULL,
    organism    TEXT    NOT NULL DEFAULT 'Homo sapiens',
    seq_type    TEXT    NOT NULL,
    sequence    TEXT    NOT NULL,
    length      INTEGER NOT NULL,
    a_count     INTEGER NOT NULL DEFAULT 0,
    t_count     INTEGER NOT NULL DEFAULT 0,
    c_count     INTEGER NOT NULL DEFAULT 0,
    g_count     INTEGER NOT NULL DEFAULT 0,
    n_count     INTEGER NOT NULL DEFAULT 0,
    gc_content  REAL    NOT NULL DEFAULT 0,
    owner_id    INTEGER NULL REFERENCES sys_user(id) ON DELETE SET NULL,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_gene_name ON sequence(gene_name);
CREATE INDEX IF NOT EXISTS idx_seq_type ON sequence(seq_type);
CREATE INDEX IF NOT EXISTS idx_organism ON sequence(organism);
CREATE INDEX IF NOT EXISTS idx_gc_content ON sequence(gc_content);
CREATE INDEX IF NOT EXISTS idx_length ON sequence(length);

CREATE TABLE IF NOT EXISTS annotation (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    sequence_id     INTEGER NOT NULL REFERENCES sequence(id) ON DELETE CASCADE,
    version         INTEGER NOT NULL,
    go_term         TEXT NOT NULL DEFAULT '',
    description     TEXT NOT NULL DEFAULT '',
    pathway         TEXT NOT NULL DEFAULT '',
    reference_pubmed TEXT NOT NULL DEFAULT '',
    created_by      INTEGER NULL,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(sequence_id, version)
);

CREATE TABLE IF NOT EXISTS tag (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL UNIQUE,
    color      TEXT NOT NULL DEFAULT '#409EFF',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sequence_tag (
    sequence_id INTEGER NOT NULL REFERENCES sequence(id) ON DELETE CASCADE,
    tag_id      INTEGER NOT NULL REFERENCES tag(id) ON DELETE CASCADE,
    PRIMARY KEY (sequence_id, tag_id)
);

CREATE TABLE IF NOT EXISTS collection (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES sys_user(id) ON DELETE CASCADE,
    sequence_id INTEGER NOT NULL REFERENCES sequence(id) ON DELETE CASCADE,
    note        TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(user_id, sequence_id)
);

CREATE TABLE IF NOT EXISTS analysis_result (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id            INTEGER NULL REFERENCES sys_user(id) ON DELETE SET NULL,
    title              TEXT NOT NULL,
    analysis_type      TEXT NOT NULL,
    input_sequence_ids TEXT NOT NULL,
    params             TEXT NOT NULL,
    result_payload     TEXT NOT NULL,
    created_at         TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_analysis_type ON analysis_result(analysis_type);
CREATE INDEX IF NOT EXISTS idx_analysis_created ON analysis_result(created_at);

CREATE TABLE IF NOT EXISTS operation_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NULL,
    action      TEXT NOT NULL,
    target_type TEXT NOT NULL DEFAULT '',
    target_id   TEXT NOT NULL DEFAULT '',
    detail      TEXT NOT NULL DEFAULT '',
    ip          TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_log_created ON operation_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_log_action ON operation_logs(action);

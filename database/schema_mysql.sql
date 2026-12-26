-- BioSeqViz MySQL 8.0 数据库结构（生产环境）
-- 字符集 utf8mb4，InnoDB，所有业务查询均使用参数化预处理语句
CREATE DATABASE IF NOT EXISTS bioseqviz DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bioseqviz;

CREATE TABLE IF NOT EXISTS sys_user (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(64)  NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL COMMENT 'PBKDF2-HMAC-SHA256 加盐哈希',
    salt          VARCHAR(64)  NOT NULL,
    role          VARCHAR(20)  NOT NULL DEFAULT 'researcher',
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS sequence (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    accession   VARCHAR(64)  NOT NULL UNIQUE COMMENT '序列登录号，如 NM_000546',
    gene_name   VARCHAR(64)  NOT NULL,
    organism    VARCHAR(96)  NOT NULL DEFAULT 'Homo sapiens',
    seq_type    VARCHAR(16)  NOT NULL COMMENT 'DNA / RNA / PROTEIN',
    sequence    TEXT         NOT NULL COMMENT 'FASTA 原始序列（不含头部与换行）',
    length      INT UNSIGNED NOT NULL,
    a_count     INT UNSIGNED NOT NULL DEFAULT 0,
    t_count     INT UNSIGNED NOT NULL DEFAULT 0,
    c_count     INT UNSIGNED NOT NULL DEFAULT 0,
    g_count     INT UNSIGNED NOT NULL DEFAULT 0,
    n_count     INT UNSIGNED NOT NULL DEFAULT 0,
    gc_content  DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT 'GC 含量%，分母不含 N',
    owner_id    BIGINT UNSIGNED NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_gene_name (gene_name),
    INDEX idx_seq_type (seq_type),
    INDEX idx_organism (organism),
    INDEX idx_gc_content (gc_content),
    INDEX idx_length (length),
    CONSTRAINT fk_sequence_owner FOREIGN KEY (owner_id) REFERENCES sys_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS annotation (
    id             BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    sequence_id    BIGINT UNSIGNED NOT NULL,
    version        INT UNSIGNED NOT NULL,
    go_term        VARCHAR(128) NOT NULL DEFAULT '',
    description    VARCHAR(512) NOT NULL DEFAULT '',
    pathway        VARCHAR(128) NOT NULL DEFAULT '',
    reference_pubmed VARCHAR(32) NOT NULL DEFAULT '',
    created_by     BIGINT UNSIGNED NULL,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_sequence_version (sequence_id, version),
    CONSTRAINT fk_annotation_sequence FOREIGN KEY (sequence_id) REFERENCES sequence(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tag (
    id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(64) NOT NULL UNIQUE,
    color      VARCHAR(16) NOT NULL DEFAULT '#409EFF',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS sequence_tag (
    sequence_id BIGINT UNSIGNED NOT NULL,
    tag_id      BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (sequence_id, tag_id),
    CONSTRAINT fk_st_sequence FOREIGN KEY (sequence_id) REFERENCES sequence(id) ON DELETE CASCADE,
    CONSTRAINT fk_st_tag FOREIGN KEY (tag_id) REFERENCES tag(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS collection (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     BIGINT UNSIGNED NOT NULL,
    sequence_id BIGINT UNSIGNED NOT NULL,
    note        VARCHAR(256) NOT NULL DEFAULT '',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_user_sequence (user_id, sequence_id),
    CONSTRAINT fk_collection_user FOREIGN KEY (user_id) REFERENCES sys_user(id) ON DELETE CASCADE,
    CONSTRAINT fk_collection_sequence FOREIGN KEY (sequence_id) REFERENCES sequence(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS analysis_result (
    id                BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id           BIGINT UNSIGNED NULL,
    title             VARCHAR(128) NOT NULL,
    analysis_type     VARCHAR(32) NOT NULL COMMENT 'quality/volcano/ic50/km/plate',
    input_sequence_ids TEXT NOT NULL COMMENT 'JSON 数组',
    params            TEXT NOT NULL COMMENT 'JSON 对象',
    result_payload    TEXT NOT NULL COMMENT 'JSON 分析结果',
    created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_analysis_type (analysis_type),
    INDEX idx_created_at (created_at),
    CONSTRAINT fk_analysis_user FOREIGN KEY (user_id) REFERENCES sys_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS operation_logs (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     BIGINT UNSIGNED NULL,
    action      VARCHAR(64) NOT NULL,
    target_type VARCHAR(32) NOT NULL DEFAULT '',
    target_id   VARCHAR(64) NOT NULL DEFAULT '',
    detail      VARCHAR(512) NOT NULL DEFAULT '',
    ip          VARCHAR(64) NOT NULL DEFAULT '',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_log_created_at (created_at),
    INDEX idx_log_action (action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

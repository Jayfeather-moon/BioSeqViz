"""数据访问层：统一 MySQL 8.0 与本地 SQLite 的参数化查询接口。"""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse, unquote

import pymysql

from . import config


class DB:
    """对 sqlite3 / PyMySQL 的薄封装，统一使用 ? 占位符并返回 dict 行。"""

    def __init__(self, conn, dialect: str):
        self.conn = conn
        self.dialect = dialect

    def _sql(self, sql: str) -> str:
        return sql if self.dialect == "sqlite" else sql.replace("?", "%s")

    def execute(self, sql: str, params=()):
        cur = self.conn.cursor()
        cur.execute(self._sql(sql), tuple(params))
        return cur

    def fetchone(self, sql: str, params=()):
        cur = self.execute(sql, params)
        row = cur.fetchone()
        if row is None:
            return None
        if self.dialect == "sqlite":
            return dict(row)
        columns = [c[0] for c in cur.description]
        return dict(zip(columns, row))

    def fetchall(self, sql: str, params=()):
        cur = self.execute(sql, params)
        rows = cur.fetchall()
        if self.dialect == "sqlite":
            return [dict(r) for r in rows]
        columns = [c[0] for c in cur.description]
        return [dict(zip(columns, r)) for r in rows]

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        self.conn.close()


def parse_database_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme == "sqlite":
        raw_path = unquote(parsed.path)
        path = Path(raw_path) if Path(raw_path).is_absolute() else config.BASE_DIR / raw_path.lstrip("/")
        return "sqlite", {"path": str(path)}
    if parsed.scheme == "mysql":
        return "mysql", {
            "host": parsed.hostname or "127.0.0.1",
            "port": parsed.port or 3306,
            "user": unquote(parsed.username or "root"),
            "password": unquote(parsed.password or ""),
            "database": (parsed.path or "/bioseqviz").lstrip("/"),
            "charset": "utf8mb4",
            "autocommit": False,
        }
    raise ValueError(f"不支持的 DATABASE_URL 协议: {parsed.scheme}")


def connect() -> DB:
    dialect, kw = parse_database_url(config.DATABASE_URL)
    if dialect == "sqlite":
        Path(kw["path"]).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(kw["path"], timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
    else:
        conn = pymysql.connect(**kw)
    return DB(conn, dialect)


@contextmanager
def session_scope():
    db = connect()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db(with_seed: bool = True) -> None:
    """执行结构脚本；首次初始化时写入脱敏模拟示例数据。"""
    dialect, _ = parse_database_url(config.DATABASE_URL)
    schema_file = "schema_sqlite.sql" if dialect == "sqlite" else "schema_mysql.sql"
    schema_path = config.BASE_DIR / "database" / schema_file
    sql_text = schema_path.read_text(encoding="utf-8")
    with session_scope() as db:
        if dialect == "mysql":
            # 逐句执行 DDL，避免 pymysql 多语句与注释干扰
            import re
            clean = re.sub(r"^\s*--.*$", "", sql_text, flags=re.M)
            for stmt in [s.strip() for s in clean.split(";") if s.strip()]:
                db.execute(stmt)
        else:
            db.conn.executescript(sql_text)
    if with_seed:
        from .seed import seed_if_empty
        seed_if_empty()

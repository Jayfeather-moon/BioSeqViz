"""BioSeqViz Flask 应用工厂。"""
import time
from datetime import datetime

from flask import Flask, jsonify, request

from . import config, db
from .logging_util import client_ip


def create_app(with_seed: bool = True) -> Flask:
    app = Flask(__name__)
    app.config["JSON_AS_ASCII"] = False
    db.init_db(with_seed=with_seed)

    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    access_log = config.LOG_DIR / "access.log"
    error_log = config.LOG_DIR / "error.log"

    @app.before_request
    def _start_timer():
        request._start_time = time.perf_counter()

    @app.after_request
    def _cors_and_access_log(resp):
        origin = request.headers.get("Origin", "")
        allowed = config.FRONTEND_ORIGIN
        if origin == allowed or allowed == "*":
            resp.headers["Access-Control-Allow-Origin"] = origin or allowed
            resp.headers["Vary"] = "Origin"
        resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
        resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        if request.method == "OPTIONS":
            resp.status_code = 204
            return resp
        elapsed = (time.perf_counter() - getattr(request, "_start_time", time.perf_counter())) * 1000
        line = f"{datetime.now().isoformat(timespec='seconds')} {client_ip()} {request.method} {request.path} {resp.status_code} {elapsed:.1f}ms\n"
        with access_log.open("a", encoding="utf-8") as f:
            f.write(line)
        return resp

    @app.errorhandler(ValueError)
    def _bad_request(err):
        return jsonify({"error": str(err)}), 400

    @app.errorhandler(Exception)
    def _server_error(err):
        with error_log.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {request.method} {request.path} {err}\n")
        return jsonify({"error": "服务端处理失败，请查看错误日志"}), 500

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "BioSeqViz", "database": db.parse_database_url(config.DATABASE_URL)[0]})

    from .routes import analysis, annotations, auth, collections, import_fasta, logs, sequences
    app.register_blueprint(auth.bp)
    app.register_blueprint(sequences.bp)
    app.register_blueprint(import_fasta.bp)
    app.register_blueprint(annotations.bp)
    app.register_blueprint(collections.bp)
    app.register_blueprint(analysis.bp)
    app.register_blueprint(logs.bp)
    return app

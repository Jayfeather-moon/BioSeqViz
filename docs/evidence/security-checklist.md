# 安全配置清单（阿里云 ECS 实测）

采集时间：2026-12-28 14:35 CST；实例公网 IP：`39.104.24.180`；系统：Ubuntu 22.04 LTS。

## 一、网络与访问控制

| 项目 | 配置 | 验证方式 |
|---|---|---|
| VPC / 交换机 | 阿里云默认 VPC + 默认交换机 | ECS 实例详情 |
| 安全组入方向 | 仅 `22/22`（SSH）、`80/80`（HTTP），来源 `0.0.0.0/0`；未开放 443、3306、8000 | 控制台安全组规则 / 任务书允许 22·80·443 最小集，本方案放弃 HTTPS 故不开 443 |
| 安全组出方向 | 默认放行（用于 apt/pip 拉取镜像源） | 控制台安全组规则 |
| 监听端口 | `0.0.0.0:80` nginx、`0.0.0.0:22` sshd、`127.0.0.1:8000` gunicorn | `ss -lntp`：后端仅监听本机回环，不直接暴露公网 |
| 公网 IP | 阿里云分配公网 IPv4（按量付费，演示后释放） | ECS 实例详情 |

## 二、主机与 SSH 加固

| 项目 | 配置 | 验证命令与输出 |
|---|---|---|
| SSH 登录方式 | 仅密钥对 `_bioseqviz-key.pem`（RSA 私钥 600 权限，不入库） | 登录实测成功 |
| 口令登录 | 禁用 | `sshd -T` → `passwordauthentication no` |
| root 登录 | 仅允许密钥，禁止口令 | `sshd -T` → `permitrootlogin without-password` |
| 公钥认证 | 启用 | `sshd -T` → `pubkeyauthentication yes` |
| 配置文件 | `/etc/ssh/sshd_config.d/99-bioseqviz.conf` | `sshd -t` 语法校验通过，`systemctl reload ssh` |
| 演示凭据保护 | `.env` 权限 `600`，`SECRET_KEY` 由 `openssl rand -hex 32` 生成；`*.pem`、`*.key`、`.env`、`*.log` 均由 `.gitignore` 排除 | `stat -c %a /opt/bioseqviz/.env` → `600` |

## 三、应用层安全

| 项目 | 实现 | 代码位置 |
|---|---|---|
| 用户密码哈希 | PBKDF2-HMAC-SHA256 + 每用户随机盐，迭代保护，恒定时间比对 `hmac.compare_digest` | `backend/app/security.py` |
| SQL 注入防护 | 全部数据库访问使用 `?`/`%s` 参数化占位符，无字符串拼接 SQL | `backend/app/db.py` 及各 `routes/*.py` |
| 令牌签名 | HMAC-SHA256 签名令牌，含过期时间 `exp`，校验使用恒定时间比对 | `backend/app/security.py` |
| CORS 白名单 | 仅允许 `FRONTEND_ORIGIN` 指定的来源 | `backend/app/__init__.py` |
| 敏感数据 | 示例数据全部来自公共数据库片段与模拟生成，无真实患者数据；提供隐私字段扫描 | `backend/app/seed.py`、`backend/app/services/quality.py` |

## 四、日志与备份

- 访问日志 `/var/log/bioseqviz/access.log`、Gunicorn 访问/错误日志 `/var/log/bioseqviz/gunicorn-access.log`、`gunicorn-error.log`；应用关键操作日志入库 `operation_logs` 表。
- 日志轮转 `/etc/logrotate.d/bioseqviz`：每日轮转、保留 14 天、压缩、日期后缀、`copytruncate`；`logrotate -d` 校验通过。
- 每日定时备份 `/etc/cron.d/bioseqviz-backup`：每天 02:00 执行 `/opt/bioseqviz/ops/backup.sh`，在线一致性备份 SQLite 并 gzip 压缩，保留 7 份；支持配置 `OSS_BUCKET` + `ossutil` 上传 OSS。
- 恢复演练 `/opt/bioseqviz/ops/restore_drill.sh`：2026-12-28 14:35:56 执行结果 `PASS - 备份可完整恢复`，8 张表行数全部一致，详见 `backup-recovery-evidence.txt`。

## 五、已知边界（如实记录）

- 本演示按课程截止时限采用 HTTP + 公网 IP，未启用 HTTPS/SSL 证书，未绑定域名，故 443 未开放。
- 数据库采用 ECS 自建 SQLite（任务书允许「RDS 或 ECS 自建」），无 3306 端口与数据库账号弱口令；MySQL 8.0 端口与账户加固方案见 `docs/阿里云部署与安全加固实操手册.md`。
- 每日备份当前保存在 ECS 本地 `/var/backups/bioseqviz`，异地/OSS 上传需配置 `OSS_BUCKET` 与 `ossutil` 后自动生效；ECS 快照策略需在控制台手动配置。

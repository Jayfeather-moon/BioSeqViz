# 更新日志（CHANGELOG）

本项目执行「**每次更新必记日志、必同步 GitHub**」的约定：任何代码、文档、配置、数据库脚本或原型变更，均须先在本文件追加条目，再以规范提交信息提交，并同时推送至 GitHub 的 `master` 与 `dev` 分支，使更新日志与远端提交历史一一对应。

## 记录规范

- 版本号按 `v主版本.次版本.修订号` 递增；尚未归档的变更记入 `[Unreleased]`。
- 分类使用：`Added`（新增）、`Changed`（变更）、`Fixed`（修复）、`Docs`（文档）、`Chore`（工程维护）。
- 每条尽量标注对应提交短哈希，便于答辩证据追溯；涉及云端部署与安全加固的更新须附控制台/命令截图说明。

---

## [Unreleased]

## [v0.2.7] - 2026-12-28

### Added
- 新增任务书「5～8 分钟演示视频」验收材料：`BioSeqViz演示视频.mp4`（工作区根目录，5 分 46 秒、H.264、1366×920、中文字幕讲解，不入库以避免仓库膨胀），以及镜头清单 `docs/evidence/演示视频说明.md`。视频基于真实 Chrome 操作线上 ECS 站点采集，覆盖登录、检索筛选、注释、FASTA 导入、联动分析、火山图/IC50/KM/孔板、收藏与方案历史、健康检查与运维证据。

## [v0.2.6] - 2026-12-28

### Added
- 新增任务书第（三）项验收材料 `docs/evidence/network-architecture.png`：标注 EIP、安全组 22/80 最小权限、VPC 与交换机、ECS 内部 Nginx/Gunicorn/SQLite 请求链路，以及 cron 每日备份、logrotate 与恢复演练结果。

### Docs
- `README.md` 验收证据索引补充网络架构图条目。

## [v0.2.5] - 2026-12-28

### Added
- 新增 `ops/backup.sh`：使用 Python `sqlite3.backup()` 在线一致性备份，gzip 压缩并保留 7 份，支持配置 `OSS_BUCKET` + `ossutil` 上传 OSS，记录 `/var/log/bioseqviz/backup.log`；配合 `/etc/cron.d/bioseqviz-backup` 每日 02:00 自动执行。
- 新增 `ops/restore_drill.sh`：取最新备份还原至临时库，逐表核对表结构与行数并打印备份 SHA256，输出 `/var/log/bioseqviz/recovery-drill.log`；ECS 首次演练结果 `PASS`（8 表行数全部一致）。
- 新增验收证据 `docs/evidence/security-checklist.md`、`docs/evidence/backup-recovery-evidence.txt`、`docs/evidence/log-samples.txt`，覆盖安全配置清单、日志轮转与备份恢复演练记录、Web 访问/服务错误/关键操作日志样例。

### Docs
- 更新 `README.md`，补充验收证据材料索引与 ECS 日志轮转/每日备份配置说明。

## [v0.2.4] - 2026-12-28

### Added
- 新增 `ops/quick-deploy.sh`：面向按量付费 ECS 的简化 HTTP 演示一键部署脚本，自动完成系统依赖安装、代码拉取、`.env` 密钥生成（600 权限）、Python 虚拟环境与 Gunicorn systemd 服务配置、Nginx 80 端口静态前端与 `/api` 反向代理、健康检查自检，并输出前端上传命令与演示账号。

### Fixed
- `ops/quick-deploy.sh` 代码获取改为优先检测 `/root/BioSeqViz.tar.gz` 离线包：国内 ECS 访问 `raw.githubusercontent.com` / `github.com` 常被重置，改用本地打包上传可零网络依赖完成部署。
- 将脚本选项由 `set -euo pipefail` 调整为 POSIX 兼容的 `set -eu`，消除部分 ECS 环境下 `set: pipefail: invalid option name` 报错。
- 修复 Gunicorn 多 worker 并发启动时的种子数据唯一键竞态：`backend/app/seed.py` 在用户已存在时跳过重复插入；部署脚本 Gunicorn 改为单 worker `-w 1`，与 SQLite 演示场景匹配。

### Docs
- 更新 `README.md`，补充「简化 HTTP 演示部署」三步流程，与 `docs/阿里云部署与安全加固实操手册.md` 的完整 HTTPS/安全加固路径并列，便于按演示时限选择方案。

## [v0.2.3] - 2026-12-26

### Docs
- 新增 `docs/阿里云部署与安全加固实操手册.md`：按任务书 45 分权重逐项给出阿里云 ECS / VPC / 交换机 / 安全组 / EIP 创建、MySQL 8.0 端口与账户加固、Gunicorn systemd、Nginx 前后端反代、免费 SSL 证书与 HTTPS、自动快照、SSH 禁用口令、日志轮转、OSS 每日定时备份与至少一次恢复演练的完整命令、参数、验证方法与证据清单，并附故障排查与资源释放步骤。
- 更新 `README.md` 文档索引，指向实操手册与 Git 验收材料。

### Chore
- `.gitignore` 追加 `*.miora`，排除预览工具生成的媒体元数据文件，保持工作区干净。

## [v0.2.2] - 2026-12-26

### Docs
- 新增 `docs/分支结构说明.md`：记录 GitHub 仓库与 `master` / `dev` 双分支职责、分支拓扑图、37 次提交的六阶段迭代分布、`.gitignore` 排除策略实测结果与常用操作命令，作为任务书 Git 版本控制验收材料。
- 新增 `docs/evidence/git-log.png`：由真实 `git log --graph --oneline --decorate master dev`、`git branch -vv`、`git ls-remote origin master dev` 与 `git rev-list --count master` 输出渲染的验收截图，包含完整提交拓扑与分支列表。

## [v0.2.1] - 2026-12-26

### Added
- 新增 `CHANGELOG.md` 更新日志与「更新即同步 GitHub」协作约定，并在 `README.md` 中明确执行步骤。

### Fixed
- 修复本地开发服务报错 `[plugin:vite:import-analysis] Install @vitejs/plugin-vue to handle .vue files`：根因为依赖安装期间 `vite.config.js` 变更触发 Vite 自动重启，重启时 Vue 插件尚未就绪导致模块图缓存失效；通过终止旧进程、清理 `node_modules/.vite` 缓存并重启 `npm run dev` 恢复，SFC 编译与 `/api` 代理均验证正常。

## [v0.2.0] - 2026-12-26

### Added
- 建立 `frontend/`（Vue 3 + Vite + Element Plus + Vue Router + Axios）、`backend/`（Flask 3.1 + Biopython）、`database/`（MySQL 8.0 / SQLite 双结构）三层前后端分离工程，共 8 张业务表。
- 实现 9 项功能：FASTA 批量解析与导入、GC/碱基组成统计、功能注释版本追溯、标签与收藏夹、多维检索、隐私扫描与质量评分、BH-FDR 差异表达火山图、4PL IC50 拟合与 96/384 孔板筛选、KM 生存曲线与 Log-rank 检验，以及「收藏序列集 → 送入分析 → 结果回存 `analysis_result`」闭环。
- 实现参数化查询、PBKDF2-HMAC-SHA256 加盐哈希、HMAC 签名令牌、访问日志与关键操作日志，并提供覆盖 15 个核心接口的自动化自检脚本 `backend/tests/test_api.py`。
- 前端对齐参考原型 `bioseqviz-prototype.html`：5 个专业分析视图、左侧 340px 序列资产库、输入联动条与阈值滑块实时重算，`npm run build` 通过。

### Docs
- 同步 14 章正式版 `docs/选题说明表.md`（保留小组规模 1 人），新增 `docs/三层架构说明.md` 与 `docs/开发部署指南.md`。

### Chore
- `dev` 分支累计 33 次写明具体改动的规范提交（无空泛提交信息），经 `--no-ff` 合并至 `master`，对应 `8572e88` 至 `55a5d04`。

## [v0.1.0] - 2026-12-26

### Added
- 创建 GitHub 远程仓库 `https://github.com/Jayfeather-moon/BioSeqViz`，建立 `master` / `dev` 双分支。
- 提交第一版：`.gitignore`（排除密钥、依赖、日志、备份与私有数据）、`README.md`、`docs/选题说明表.md`、`prototype/index.html`（BioSeqViz 核心功能联动闭环原型图）。

### Changed
- 按用户编辑将选题说明表小组规模调整为 1 人并规范 Markdown 表格排版（`d6a5bb8`）。

---

参考提交：`9dd0372`（初始化）、`d6a5bb8`（选题说明表修订）、`55a5d04`（三层实现合并）、`91bffad`（依赖锁定文件）。

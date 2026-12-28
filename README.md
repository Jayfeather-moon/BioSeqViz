# BioSeqViz —— 生物信息序列注释与可视化分析平台

《计算机网络》综合实践项目选题（已确认）。由「生物信息序列注释检索与收藏平台」与「BioViz 生物医药数据可视化分析平台」融合而成，实现「从序列资产到科学结论」的一站式闭环。

## 核心功能

**A 组 · 序列资产库**
- A1 FASTA 录入与自动解析（DNA/RNA/蛋白类型识别、非法字符校验、批量导入）
- A2 序列统计与组成分析（长度、A/T/C/G/N 计数、GC 含量分母不含 N）
- A3 功能注释与版本追溯（基因名、GO 术语、通路、文献来源，每次修改生成新版本）
- A4 标签、收藏夹与多维检索（关键词、类型、物种、GC/长度区间、motif 子串）

**B 组 · 专业分析引擎**
- B1 数据质量与隐私扫描
- B2 差异表达分析（火山图，BH-FDR 校正）
- B3 剂量-反应分析（4PL 拟合 IC50）
- B4 生存分析（KM 曲线 + Log-rank 检验）
- B5 高通量孔板筛选（96/384 孔板、Z' 因子、边缘孔标记）

**C1 联动闭环**：收藏/标签序列集 → 一键送入分析 → 结果回存 `analysis_result`，可复现与共享。

## 技术栈

| 层次 | 选型 |
|---|---|
| 前端 | Vue 3 + Vite + Element Plus + ECharts + Axios |
| 后端 | Python Flask（FASTA 解析可辅助 Biopython） |
| 数据库 | MySQL 8.0 |
| Web 服务器 | Nginx + Gunicorn |
| 部署 | 阿里云 ECS + VPC + 交换机 + 安全组（22/80/443）+ 弹性公网 IP + HTTPS |
| 协作 | Git（GitHub / Gitee），`master` / `dev` 双分支 |

## 仓库与分支规范

- `master`：稳定可运行版本；`dev`：功能开发分支，测试通过后合并至 `master`。
- 提交信息须写明具体改动，例如 `feat: 实现FASTA解析与GC含量计算`、`fix: 修复含N序列GC分母计算`，禁止 `update`、`fix` 一类空泛信息。
- 全组累计不少于 20 次有效提交，分布在 2 周内；`.gitignore` 已排除密钥、依赖与日志。
- 所有示例数据须脱敏或模拟生成，严禁使用真实患者数据。
- **每次更新必同步 GitHub**：每次代码、文档、配置或原型变更后，须先在 `CHANGELOG.md` 追加条目（日期、分类、改动说明、对应提交），再提交并推送 `master` 与 `dev` 两支：
  ```bash
  git add -A
  git commit -m "<type>: 写明具体改动内容>"
  git push origin master dev
  ```
  更新日志与远端提交历史须保持一致，作为任务书 Git 版本控制与过程证据。

## 目录结构

```
.
├── .gitignore          # 排除密钥、依赖、日志、备份与上传数据
├── .env.example        # 环境变量模板（不含真实凭据）
├── README.md           # 项目说明
├── docs/               # 14 章选题说明表、三层架构说明、开发部署指南、阿里云部署实操手册、分支结构说明与验收证据
├── prototype/          # 融合版高保真交互原型（离线可打开）
├── database/           # MySQL 8.0 / SQLite 结构脚本
├── backend/            # Flask 服务端、分析服务、API 与自检脚本
└── frontend/           # Vue 3 + Vite + Element Plus 前端
```

## 本地运行

```bash
# 后端（默认 SQLite，自动初始化 7 条示例序列）
cd backend && ../.venv/Scripts/python.exe run.py

# 前端（另开终端，Vite 代理 /api 至 127.0.0.1:5000）
cd frontend && npm install && npm run dev
```

演示账号 `demo` / `demo123456`。

### 简化 HTTP 演示部署（阿里云 ECS，免域名免 HTTPS）

创建 ECS 时选择「密钥对」登录并放行安全组 22/80 端口后，在服务器上执行：

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/Jayfeather-moon/BioSeqViz/master/ops/quick-deploy.sh) <ECS公网IP>
```

随后在本地上传已构建的前端静态文件并访问：

```bash
scp -i bioseqviz-key.pem -r frontend/dist/* root@<ECS公网IP>:/var/www/bioseqviz/
# 浏览器打开 http://<ECS公网IP>/api/health 与 http://<ECS公网IP>
```

### 运维与验收证据

- 网络架构图：`docs/evidence/network-architecture.png`（EIP → 安全组 22/80 → VPC 交换机 → ECS Nginx/Gunicorn/SQLite → 每日备份与日志轮转）
- 安全配置清单：`docs/evidence/security-checklist.md`
- 每日备份与恢复演练记录：`docs/evidence/backup-recovery-evidence.txt`（对应 `ops/backup.sh`、`ops/restore_drill.sh`，cron 每日 02:00 执行）
- 日志样例：`docs/evidence/log-samples.txt`（logrotate 每日轮转、保留 14 天）
- Git 验收材料：`docs/分支结构说明.md` 与 `docs/evidence/git-log.png`
- 演示视频说明：`docs/evidence/演示视频说明.md`（5 分 46 秒录屏视频文件保存在工作区根目录 `BioSeqViz演示视频.mp4`）

本地联调与生产部署要点见 `docs/开发部署指南.md`；**阿里云 ECS 部署、HTTPS、安全加固、日志轮转、OSS 每日备份与恢复演练的逐步实操**见 `docs/阿里云部署与安全加固实操手册.md`。

## 原型图

打开 `prototype/index.html` 可查看「序列资产库 ↔ BioViz 专业分析引擎」联动闭环的高保真单屏原型；前端页面与该原型视觉、交互一致，数据全部来自后端 API。

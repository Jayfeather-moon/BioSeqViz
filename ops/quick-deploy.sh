#!/usr/bin/env bash
# BioSeqViz 简化 HTTP 演示一键部署脚本
# 适用系统：Ubuntu 22.04 / Alibaba Cloud Linux 3（root 执行）
# 用法：bash quick-deploy.sh <ECS公网IP>
# 部署结构：Nginx(80) 静态前端 /var/www/bioseqviz + /api 反代 -> Gunicorn(127.0.0.1:8000) -> SQLite
set -euo pipefail

PUBLIC_IP="${1:-}"
if [ -z "$PUBLIC_IP" ]; then
  echo "用法: bash $0 <ECS公网IP>"
  exit 1
fi

echo "==> [1/7] 安装系统依赖"
if command -v apt-get >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -y
  apt-get install -y python3 python3-pip python3-venv nginx openssl curl git
elif command -v dnf >/dev/null 2>&1; then
  dnf install -y python3 python3-pip python3-virtualenv nginx openssl curl git
else
  echo "不支持的发行版，请使用 Ubuntu 22.04 或 Alibaba Cloud Linux 3"
  exit 1
fi

echo "==> [2/7] 获取项目代码"
if [ -f /root/BioSeqViz.tar.gz ]; then
  rm -rf /opt/bioseqviz
  mkdir -p /opt/bioseqviz
  tar -xzf /root/BioSeqViz.tar.gz -C /opt/bioseqviz --strip-components=1
  echo "已从本地 /root/BioSeqViz.tar.gz 解压代码（离线部署，不依赖 GitHub）"
elif [ ! -d /opt/bioseqviz/.git ]; then
  rm -rf /opt/bioseqviz
  if ! git clone --depth 1 https://github.com/Jayfeather-moon/BioSeqViz.git /opt/bioseqviz; then
    echo "GitHub 拉取失败：可将项目打包为 /root/BioSeqViz.tar.gz 后重新运行本脚本"
    exit 1
  fi
else
  git -C /opt/bioseqviz pull --ff-only || true
fi

echo "==> [3/7] 生成环境与目录"
mkdir -p /var/lib/bioseqviz /var/log/bioseqviz /var/www/bioseqviz
if [ ! -f /opt/bioseqviz/.env ]; then
  cat > /opt/bioseqviz/.env <<EOF
DATABASE_URL=sqlite:////var/lib/bioseqviz/bioseqviz.db
SECRET_KEY=$(openssl rand -hex 32)
FLASK_DEBUG=0
FRONTEND_ORIGIN=http://${PUBLIC_IP}
LOG_DIR=/var/log/bioseqviz
EOF
fi
chmod 600 /opt/bioseqviz/.env

echo "==> [4/7] 安装 Python 依赖"
if [ ! -x /opt/bioseqviz/.venv/bin/gunicorn ]; then
  python3 -m venv /opt/bioseqviz/.venv
  /opt/bioseqviz/.venv/bin/pip install -q --upgrade pip
  /opt/bioseqviz/.venv/bin/pip install -q -i https://pypi.tuna.tsinghua.edu.cn/simple \
    -r /opt/bioseqviz/backend/requirements.txt gunicorn
fi

echo "==> [5/7] 配置并启动 Gunicorn 服务"
cat > /etc/systemd/system/bioseqviz.service <<EOF
[Unit]
Description=BioSeqViz Flask API (Gunicorn)
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/bioseqviz/backend
EnvironmentFile=/opt/bioseqviz/.env
ExecStart=/opt/bioseqviz/.venv/bin/gunicorn -w 2 -b 127.0.0.1:8000 --access-logfile /var/log/bioseqviz/gunicorn-access.log --error-logfile /var/log/bioseqviz/gunicorn-error.log "app:create_app()"
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --now bioseqviz

echo "==> [6/7] 配置并启动 Nginx（80 端口）"
rm -f /etc/nginx/sites-enabled/default /etc/nginx/conf.d/default.conf
cat > /etc/nginx/conf.d/bioseqviz.conf <<EOF
server {
    listen 80 default_server;
    server_name ${PUBLIC_IP} _;
    root /var/www/bioseqviz;
    index index.html;
    client_max_body_size 20m;

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    location /assets/ { expires 30d; }
    location / { try_files \$uri \$uri/ /index.html; }
}
EOF
nginx -t
systemctl enable --now nginx
systemctl reload nginx

echo "==> [7/7] 自检"
sleep 2
curl -fsS http://127.0.0.1:8000/api/health && echo ""
curl -fsS http://127.0.0.1/api/health && echo ""

echo ""
echo "================================================"
echo "后端服务状态：systemctl status bioseqviz"
echo "健康检查地址：http://${PUBLIC_IP}/api/health"
echo "前端上传命令（在本地 Git Bash 执行，替换为实际密钥路径与 IP）："
echo "  scp -i bioseqviz-key.pem -r frontend/dist/* root@${PUBLIC_IP}:/var/www/bioseqviz/"
echo "演示账号：demo / demo123456"
echo "================================================"
if [ ! -f /var/www/bioseqviz/index.html ]; then
  echo "注意：尚未上传前端静态文件，请执行上面的 scp 命令后访问 http://${PUBLIC_IP}"
fi

# 行为实验数据采集工具 — Windows 安装部署指南

本文档提供两种在 Windows 系统上运行本系统的方式：**方式一（推荐）** 仅需安装 Python 即可一键启动；**方式二** 可将系统打包为独立 EXE，无需 Python 环境即可在任意 Windows 电脑上运行。

---

## 系统要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Windows 10 / 11（64位） |
| Python | 3.9 及以上（方式一必需，方式二仅打包时需要） |
| Node.js | 18 及以上（仅在需要修改前端代码时安装） |
| 磁盘空间 | 约 200 MB（含依赖） |
| 浏览器 | Chrome / Edge / Firefox 等现代浏览器 |

> 本系统使用 SQLite 数据库，无需额外安装数据库软件，所有数据存储在项目根目录的 `experiment.db` 文件中。

---

## 方式一：Python 直接运行（推荐）

这是最简单的方式，适合大多数场景。

### 第一步：安装 Python

如果电脑上尚未安装 Python，请按以下步骤操作：

1. 访问 Python 官网下载页面：https://www.python.org/downloads/
2. 下载 Python 3.12 或 3.11 的 Windows 安装包（选择 "Windows installer (64-bit)"）
3. 运行安装程序，**务必勾选底部的 "Add Python to PATH"**（这一步非常重要）
4. 点击 "Install Now" 完成安装

安装完成后，打开命令提示符（按 `Win + R`，输入 `cmd`，回车），输入以下命令验证：

```
python --version
```

如果显示类似 `Python 3.12.x` 的版本号，说明安装成功。

### 第二步：解压项目文件

将收到的 `behavioral-experiment-app.zip` 压缩包解压到任意目录，例如：

```
D:\behavioral-experiment-app\
```

解压后的目录结构如下：

```
behavioral-experiment-app\
├── backend\          ← 后端 Python 代码
├── frontend\         ← 前端 Vue.js 源码（无需修改可忽略）
├── static\           ← 前端构建产物（已包含）
├── templates\        ← HTML 模板
├── experiment.db     ← SQLite 数据库文件
├── requirements.txt  ← Python 依赖清单
├── start.bat         ← 一键启动脚本
├── build.py          ← PyInstaller 打包脚本
└── ...
```

### 第三步：一键启动

双击项目根目录下的 **`start.bat`** 文件即可。脚本会自动完成以下操作：

1. 检查 Python 环境
2. 安装所需的 Python 依赖包（首次运行需要联网，约 1 分钟）
3. 启动 Flask 服务并自动打开浏览器

启动成功后，命令行窗口会显示：

```
══════════════════════════════════════════════
  行为实验数据采集工具
  访问地址: http://localhost:5000
  按 Ctrl+C 停止服务
══════════════════════════════════════════════
```

浏览器会自动打开 `http://localhost:5000`，即可开始使用。

> **注意**：运行期间请勿关闭命令行窗口，关闭窗口等于停止服务。

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 被试（示例） | subject0001 | 123456 |

管理员可在后台创建更多被试账号。

---

## 方式二：打包为独立 EXE（免安装分发）

如果需要在没有 Python 的电脑上运行，可以先在自己电脑上打包为 EXE，然后将打包产物复制到目标电脑。

### 打包步骤

1. 确保本机已安装 Python 3.9+（参考方式一的第一步）
2. 双击项目根目录下的 **`build_exe.bat`**
3. 等待打包完成（约 2-5 分钟）
4. 打包产物在 `dist\behavioral_experiment\` 目录中

### 分发与使用

将 `dist\behavioral_experiment\` 整个文件夹复制到目标电脑的任意位置，双击其中的 **`启动实验系统.bat`** 即可运行，无需安装 Python 或任何依赖。

> **注意**：`experiment.db` 数据库文件会在首次运行时自动创建在 EXE 所在目录。如果需要保留已有数据，请将原来的 `experiment.db` 文件复制到 EXE 所在目录。

---

## 局域网多人访问

本系统支持局域网内多台电脑同时访问，适合实验室环境下多名被试同时参与实验。

### 配置步骤

1. 在运行系统的电脑（服务器）上，按 `Win + R` 输入 `cmd`，执行 `ipconfig` 查看本机 IP 地址（通常是 `192.168.x.x`）
2. 正常启动系统（双击 `start.bat`）
3. 其他电脑（被试端）在浏览器中输入 `http://192.168.x.x:5000`（将 IP 替换为服务器的实际 IP）

### Windows 防火墙设置

如果其他电脑无法访问，需要在服务器电脑上开放 5000 端口：

1. 打开"Windows Defender 防火墙" → "高级设置"
2. 点击左侧"入站规则" → 右侧"新建规则"
3. 选择"端口" → "TCP" → 特定本地端口输入 `5000`
4. 选择"允许连接" → 全部勾选 → 命名为"行为实验系统"

完成后，局域网内的其他电脑即可通过 IP 地址访问实验系统。

---

## 数据备份与恢复

所有实验数据存储在项目根目录的 **`experiment.db`** 文件中。

| 操作 | 方法 |
|------|------|
| 备份数据 | 停止服务后，复制 `experiment.db` 文件到安全位置 |
| 恢复数据 | 将备份的 `experiment.db` 文件覆盖到项目根目录，重新启动 |
| 重置数据 | 删除 `experiment.db` 文件，重新启动（系统会自动创建空数据库） |
| 导出数据 | 管理员登录后，在"数据导出"页面下载 Excel 文件 |

> **重要**：备份和恢复操作请在停止服务后进行，避免数据损坏。

---

## 修改前端代码（可选）

如果需要修改前端界面，需要额外安装 Node.js 并重新构建前端。

### 安装 Node.js

1. 访问 https://nodejs.org/ 下载 LTS 版本
2. 运行安装程序，按默认选项安装即可

### 构建前端

在项目根目录打开命令提示符，执行：

```bash
cd frontend
npm install
npm run build
```

构建完成后，前端文件会自动输出到 `static\` 目录，重新启动 Flask 服务即可生效。

---

## 常见问题

### Q: 双击 start.bat 闪退

**原因**：Python 未正确安装或未添加到 PATH。

**解决**：打开命令提示符，手动输入 `python --version`。如果提示"不是内部或外部命令"，说明 Python 未加入 PATH。请重新安装 Python 并勾选 "Add Python to PATH"。

### Q: 启动后浏览器显示"无法访问此网站"

**原因**：浏览器打开过快，服务尚未完全启动。

**解决**：等待命令行窗口显示"访问地址: http://localhost:5000"后，手动刷新浏览器页面。

### Q: pip install 报错或超时

**原因**：网络问题或 pip 源不稳定。

**解决**：使用国内镜像源安装。在命令提示符中执行：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q: 端口 5000 被占用

**原因**：其他程序占用了 5000 端口。

**解决**：打开命令提示符，执行 `netstat -ano | findstr :5000` 查看占用进程，结束该进程后重试。或者修改 `backend\app.py` 文件最后几行中的 `port = 5000` 为其他端口号（如 8080）。

### Q: 数据库被清空了

**原因**：`experiment.db` 文件被删除或覆盖。

**解决**：如果有备份，将备份文件复制回项目根目录。如果没有备份，只能重新开始采集数据。建议定期备份 `experiment.db` 文件。

---

## 文件说明

| 文件/目录 | 说明 |
|-----------|------|
| `start.bat` | 一键启动脚本，双击即可运行系统 |
| `build_exe.bat` | 一键打包脚本，将系统打包为独立 EXE |
| `backend\` | Flask 后端代码 |
| `frontend\` | Vue.js 前端源码 |
| `static\` | 前端构建产物（Flask 直接服务） |
| `experiment.db` | SQLite 数据库（所有实验数据） |
| `requirements.txt` | Python 依赖清单 |
| `build.py` | PyInstaller 打包配置脚本 |

---

## 技术架构概览

本系统采用前后端分离架构，后端使用 Flask（Python）提供 API 服务，前端使用 Vue.js 3 + Element Plus 构建用户界面，数据库使用 SQLite 实现零配置部署。系统在生产模式下由 Flask 直接服务前端静态文件，无需额外的 Web 服务器。

```
浏览器 ──HTTP──▶ Flask (端口5000)
                   ├── /api/*     → 后端API路由
                   └── /*         → 前端静态文件 (static/)
                        └── Vue.js SPA (Hash路由)
```

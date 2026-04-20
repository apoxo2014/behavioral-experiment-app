# 行为实验数据采集工具

一个面向行为经济学研究的在线实验平台，支持 Holt-Laury 风险偏好测量、前景理论参数化、数据交易情景决策三项实验的完整流程管理。

---

## 系统架构

本系统采用前后端分离架构，前端使用 Vue 3 + Element Plus 构建，后端使用 Flask + SQLite 构建。前端构建后的静态文件由 Flask 直接托管，实现单体部署。

| 层级 | 技术栈 | 说明 |
|------|--------|------|
| 前端 | Vue 3 + Vite + Element Plus + Pinia | SPA 单页应用，Hash 路由模式 |
| 后端 | Flask + Flask-SQLAlchemy + Flask-Login | RESTful API，Session 认证 |
| 数据库 | SQLite | 零配置，数据文件 `experiment.db` |
| 打包 | PyInstaller | 可选，生成免安装可执行文件 |

---

## 功能概览

### 被试端

被试通过分配的账号登录后，按顺序完成三项实验：

**实验一：Holt-Laury 风险偏好测量** — 共 10 道选择题，每题在确定收益（方案 A）和概率收益（方案 B）之间选择。完成后系统随机抽取一题计算实际收益。

**实验二：前景理论参数化** — 分为收益域（7 题）、损失域（7 题）、混合域（7 题）共 21 道选择题，用于估计被试的风险态度参数。完成后随机抽取一题计算收益。

**实验三：数据交易情景决策** — 6 轮正式实验 + 1 轮认真检测。每轮被试扮演数据经纪商，在给定数据价值和需求区间下决定是否参与交易、选择采购模式和采购量。系统根据随机生成的真实需求计算利润。

每项实验均包含说明页、理解测试、正式实验、结果展示四个阶段。全部完成后可查看最终收益汇总。

### 管理员端

管理员通过侧边栏导航访问以下功能：

**总览仪表盘** — 显示被试总数、已完成/进行中/未开始人数，以及进度分布条形图。

**用户管理** — 批量生成被试账号、重置密码、启用/禁用账号、编辑姓名、删除用户。

**参数配置** — 在线调整全局参数（基础报酬、最低报酬）、实验一参数（方案金额）、实验二参数（各域金额）、实验三参数（成本系数、需求区间、价格等），以及每轮的价值等级和业务价值。

**数据导出** — 一键导出包含 4 个 Sheet 的 Excel 文件：被试总表、实验一明细、实验二明细、实验三明细。

---

## 快速开始

### 方式一：源码运行（推荐开发调试）

**环境要求：** Python 3.9+、Node.js 18+、pnpm

```bash
# 1. 克隆或解压项目
cd behavioral-experiment-app

# 2. 安装后端依赖
pip install -r requirements.txt

# 3. 安装并构建前端
cd frontend
pnpm install
pnpm build
cd ..

# 4. 启动服务
cd backend
python app.py
```

服务启动后会自动打开浏览器访问 `http://localhost:5000`。

**默认管理员账号：** `admin` / `admin123`

### 方式二：PyInstaller 打包（推荐分发部署）

```bash
# 1. 确保前端已构建（static/ 目录存在）
# 2. 安装 PyInstaller
pip install pyinstaller

# 3. 运行打包脚本
python build.py
```

打包完成后，`dist/behavioral_experiment/` 目录即为完整的可分发程序：

- **Windows：** 双击 `启动实验系统.bat`
- **macOS/Linux：** 运行 `./启动实验系统.sh`

### 方式三：前后端分离开发

```bash
# 终端1：启动后端
cd backend
python app.py

# 终端2：启动前端开发服务器
cd frontend
pnpm dev
```

前端开发服务器运行在 `http://localhost:5173`，API 请求通过 Vite 代理转发到后端 5000 端口。

---

## 项目结构

```
behavioral-experiment-app/
├── backend/                    # Flask 后端
│   ├── app.py                  # 应用入口
│   ├── models/                 # 数据模型
│   │   ├── __init__.py         # SQLAlchemy 实例
│   │   ├── user.py             # 用户模型（Subject/Admin）
│   │   ├── experiment.py       # 实验数据模型
│   │   └── config.py           # 配置参数模型
│   ├── routes/                 # API 路由
│   │   ├── auth.py             # 认证（登录/登出/修改密码）
│   │   ├── experiment.py       # 实验流程 API
│   │   ├── admin.py            # 管理员 API
│   │   └── export.py           # 数据导出 API
│   └── services/               # 业务逻辑
│       ├── config_service.py   # 配置管理
│       ├── experiment_engine.py# 实验引擎（收益计算/抽奖）
│       └── user_service.py     # 用户管理
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── Login.vue       # 登录页
│   │   │   ├── FirstLogin.vue  # 首次登录设置
│   │   │   ├── experiment/     # 被试端页面
│   │   │   │   ├── ExperimentHub.vue   # 实验中心
│   │   │   │   ├── Experiment1.vue     # 实验一
│   │   │   │   ├── Experiment2.vue     # 实验二
│   │   │   │   ├── Experiment3.vue     # 实验三
│   │   │   │   ├── FinalResult.vue     # 最终结果
│   │   │   │   └── Profile.vue         # 个人信息
│   │   │   └── admin/          # 管理员端页面
│   │   │       ├── AdminLayout.vue     # 管理后台布局
│   │   │       ├── Dashboard.vue       # 总览仪表盘
│   │   │       ├── Users.vue           # 用户管理
│   │   │       ├── Config.vue          # 参数配置
│   │   │       └── Export.vue          # 数据导出
│   │   ├── stores/             # Pinia 状态管理
│   │   ├── api/                # API 封装
│   │   └── router/             # 路由配置
│   └── vite.config.js          # Vite 配置
├── static/                     # 前端构建输出（Flask 托管）
├── experiment.db               # SQLite 数据库（运行时生成）
├── requirements.txt            # Python 依赖
├── build.py                    # PyInstaller 打包脚本
└── README.md                   # 本文件
```

---

## API 接口文档

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 登录 |
| POST | `/api/auth/logout` | 登出 |
| GET | `/api/auth/me` | 获取当前用户信息 |
| POST | `/api/auth/first-login` | 首次登录设置密码和姓名 |
| POST | `/api/auth/change-password` | 修改密码 |

### 实验接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/experiment/progress` | 获取实验进度 |
| POST | `/api/experiment/consent` | 同意知情同意书 |
| POST | `/api/experiment/advance-stage` | 推进实验阶段 |
| GET | `/api/experiment/exp1/questions` | 获取实验一题目配置 |
| POST | `/api/experiment/exp1/submit` | 提交实验一答案 |
| GET | `/api/experiment/exp1/result` | 获取实验一结果 |
| GET | `/api/experiment/exp2/questions` | 获取实验二题目配置 |
| POST | `/api/experiment/exp2/submit` | 提交实验二答案 |
| GET | `/api/experiment/exp2/result` | 获取实验二结果 |
| GET | `/api/experiment/exp3/config` | 获取实验三当前轮配置 |
| POST | `/api/experiment/exp3/submit-round` | 提交实验三轮次结果 |
| GET | `/api/experiment/exp3/attention-check` | 查询认真检测状态 |
| POST | `/api/experiment/exp3/attention-check` | 提交认真检测答案 |
| GET | `/api/experiment/exp3/result` | 获取实验三结果 |
| GET | `/api/experiment/final-result` | 获取最终结果汇总 |

### 管理员接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/admin/stats` | 获取统计数据 |
| GET | `/api/admin/subjects` | 获取被试列表 |
| POST | `/api/admin/subjects/batch-create` | 批量创建被试 |
| PUT | `/api/admin/subjects/<id>/reset-password` | 重置密码 |
| PUT | `/api/admin/subjects/<id>/toggle-active` | 启用/禁用 |
| PUT | `/api/admin/subjects/<id>/update-name` | 修改姓名 |
| DELETE | `/api/admin/subjects/<id>` | 删除被试 |
| GET | `/api/admin/configs` | 获取所有配置 |
| PUT | `/api/admin/configs/<id>` | 更新配置项 |
| GET | `/api/admin/configs/rounds` | 获取轮次配置 |
| PUT | `/api/admin/configs/rounds` | 更新轮次配置 |

### 导出接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/export/excel` | 导出 Excel 文件 |

---

## 实验流程说明

### 阶段推进机制

系统通过 `currentStage` 字段跟踪每个被试的实验进度，阶段按固定顺序推进：

```
not_started → exp1_intro → exp1_test → exp1_running → exp1_result
            → exp2_intro → exp2_test → exp2_running → exp2_result
            → exp3_intro → exp3_test → exp3_running → exp3_result
            → completed
```

每个实验包含四个子阶段：`intro`（说明）→ `test`（理解测试）→ `running`（正式实验）→ `result`（结果展示）。

### 收益计算规则

**实验一：** 完成全部 10 题后，系统随机抽取 1 题，根据被试选择和随机数决定实际收益。选 A 获得确定金额；选 B 按概率获得高/低金额。

**实验二：** 完成全部 21 题后，系统随机抽取 1 题，按类似规则计算收益。损失域和混合域可能产生负收益。

**实验三：** 完成 6 轮后，系统随机抽取 1 轮的利润作为该实验收益。利润 = 收入 - 成本，具体计算取决于采购模式（固定采购/按需采购/订阅制）。

**最终总收益 = 基础报酬 + 实验一收益 + 实验二收益 + 实验三收益**

若总收益低于最低报酬阈值，则按最低报酬发放。认真检测未通过的实验，其收益计为 0。

---

## 配置参数说明

所有参数均可在管理员后台的"参数配置"页面在线修改，修改后立即生效。

### 全局参数

| 参数名 | 默认值 | 说明 |
|--------|--------|------|
| base_reward | 10 | 基础报酬（元） |
| min_total_payment | 10 | 最低总报酬（元） |

### 实验一参数

| 参数名 | 默认值 | 说明 |
|--------|--------|------|
| option_a_amount | 2 | 方案 A 确定金额（元） |
| option_b_high | 5 | 方案 B 高收益金额（元） |
| option_b_low | 0 | 方案 B 低收益金额（元） |

### 实验二参数

| 参数名 | 默认值 | 说明 |
|--------|--------|------|
| gain_amount | 3 | 收益域获得金额（元） |
| loss_amount | 2 | 损失域损失金额（元） |
| mixed_gain | 5 | 混合域获得金额（元） |
| mixed_loss | 3 | 混合域损失金额（元） |

### 实验三参数

| 参数名 | 默认值 | 说明 |
|--------|--------|------|
| exchange_rate | 99 | 实验币兑换比例 |
| num_rounds | 10 | 正式轮次数 |
| demand_lower | 50 | 需求下界 |
| cost_coefficient | 2.3 | 成本系数 |
| fixed_purchase_quantity | 500 | 固定采购量 |
| on_demand_premium_rate | 50 | 按需采购溢价率(%) |
| subscription_fee | 3000 | 订阅制固定费用 |
| subscription_unit_cost | 3.4 | 订阅制单位成本 |
| demand_upper | 85 | 需求上界 |
| fixed_unit_cost | 2.7 | 固定采购单位成本 |
| on_demand_unit_cost | 4.1 | 按需采购单位成本 |

---

## 常见问题

**Q: 如何重置数据库？**
删除项目根目录下的 `experiment.db` 文件，重启服务即可自动重建。

**Q: 如何修改管理员密码？**
目前管理员密码在 `services/user_service.py` 的 `ensure_admin_exists()` 函数中设置，默认为 `admin123`。修改后需删除数据库重建。

**Q: 打包后数据库存储在哪里？**
数据库文件 `experiment.db` 存储在可执行文件所在目录。

**Q: 如何在局域网内让多台电脑访问？**
服务默认监听 `0.0.0.0:5000`，同一局域网内的其他设备可通过 `http://服务器IP:5000` 访问。确保防火墙允许 5000 端口通信。

**Q: 前端如何重新构建？**
```bash
cd frontend
pnpm install
pnpm build
```
构建产物会输出到 `../static/` 目录。

---

## 技术细节

### 数据库表结构

| 表名 | 说明 |
|------|------|
| subjects | 用户表（被试和管理员共用，通过 role 字段区分） |
| experiment_progress | 实验进度表（每个被试一条记录） |
| exp1_answers | 实验一答题记录 |
| exp2_answers | 实验二答题记录 |
| exp3_rounds | 实验三轮次记录 |
| exp3_attention_check | 实验三认真检测记录 |
| experiment_results | 实验结果汇总表 |
| config_params | 参数配置表 |

### 安全机制

系统使用 Flask-Login 进行会话管理，密码使用 bcrypt 哈希存储。API 路由通过 `@login_required` 装饰器保护，管理员接口额外检查 `role == 'admin'`。

### 随机数控制

实验中的随机事件（抽题、生成需求）均使用 Python 标准库 `random` 模块，种子由系统时间生成。每次随机结果会记录在数据库中，确保可追溯。

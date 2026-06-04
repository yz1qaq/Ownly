# Ownly

Ownly 是一个个人数字博物馆原型，用来记录、展示和管理用户拥有的物品。当前版本以“拼豆风虚拟家园”为视觉基调，把物品放入不同主题场馆和二级空间中展示。

## 已实现功能

- 登录/注册入口界面：开发阶段可直接进入主界面。
- 一级地图展馆：生活馆、数码馆、收藏馆、记忆馆、资产馆。
- 二级空间地图：
  - 生活馆：衣橱间、鞋墙、美妆台、日用柜、运动角、其他
  - 数码馆：电子产品、游戏存储、其他
  - 收藏馆：球鞋、球衣、手办、潮玩、其他
  - 记忆馆：礼物盒、信件夹、票据墙、成长档案、重要时刻、其他
  - 资产馆：车库、房产、其他
- 展览橱窗：展示指定二级空间中的物品。
- 添加物品：上传原始图片、名称、购买日期、金额、故事、购买来源、补充信息。
- 拼豆风生成：后端调用 DashScope/Qwen Image 生成统一风格物品图。
- 确认/重新生成：用户确认生成图后才正式保存入库。
- 编辑和删除物品。
- 详细信息弹窗：展示藏品编号、真实图片、购买来源、故事等字段。
- 分级列表视图：按一级馆、二级空间查看所有藏品。
- 搜索与刷新。
- 设置页占位：预留 API-Key、base_url、model_name 等助手配置。
- 本地 MySQL 存储：使用 Docker MySQL 作为本地数据库。

## 技术栈

- 前端：React、Vite、lucide-react
- 后端：FastAPI、PyMySQL、DashScope
- 数据库：MySQL 8
- 图片存储：本地文件夹，数据库只保存路径

## 数据结构

当前后端使用以下核心表：

- `halls`：一级场馆
- `spaces`：二级空间
- `items`：物品实例，一行代表一件唯一藏品
- `item_images`：物品图片，包括真实图、生成图、主图
- `users`：开发阶段登录注册表

一件物品只能属于一个一级馆和一个二级空间。即使两个物品名称或外观相同，只要用户分开上传或放入不同空间，就会被视为两件不同藏品。

## 本地启动

### 1. 安装前端依赖

```bash
npm install
```

### 2. 准备前端配置

```bash
cp ownly.config.example.js ownly.config.js
```

如需修改前端端口或后端地址，编辑 `ownly.config.js`。

### 3. 准备后端配置

```bash
cp backend/config.example.py backend/config.py
cp backend/.env.example backend/.env
```

然后在 `backend/.env` 中配置你的 `DASHSCOPE_API_KEY` 和 MySQL 信息。

### 4. 启动 MySQL

```bash
docker run -d \
  --name ownly-mysql \
  -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=change_me \
  -e MYSQL_DATABASE=ownly \
  -v ownly_mysql_data:/var/lib/mysql \
  mysql:8.0
```

### 5. 安装后端依赖

```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
```

### 6. 启动后端

```bash
npm run backend
```

默认后端地址为 `http://127.0.0.1:8001`。

### 7. 启动前端

```bash
npm run dev
```

默认前端地址为 `http://127.0.0.1:5173`。

## 不上传到仓库的内容

以下内容属于本地环境、敏感信息、运行产物或生成文件，不应提交到 GitHub：

- `backend/.env`
- `backend/config.py`
- `ownly.config.js`
- `backend/.venv/`
- `node_modules/`
- `dist/`
- `backend/data/`
- `backend/logs/`
- 浏览器调试目录与本地截图

仓库中只保留 `*.example` 配置模板。

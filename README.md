# 青岚 Grove · 校园植物图鉴与认养平台

一个完整的前后端项目：Django 后端 + 模板渲染前端，主题是**校园植物图鉴与认养**。用实拍照片与图鉴档案记录植物形态，用首页的苔藓根须 3D 场景营造氛围，用图鉴手记记录时间，用认养把「看见」变成「守护」。

- 技术栈：Python 3.10+ / Django（SQLite、Django Admin、模板系统、原生 JS + CSS）
- 项目源码：[`grove_site/`](grove_site/)（详细说明见 [grove_site/README.md](grove_site/README.md)）
- 部署经验分享：[`docs/独立站免费部署实测_经验分享.md`](docs/独立站免费部署实测_经验分享.md)

## 功能概览

- **用户体系**：注册、登录、登出，管理员后台 `/admin/`
- **植物图鉴**：列表分页、关键词搜索、科属分类筛选、详情页（实物照片、署名与授权、档案、同科属邻居）
- **图鉴手记**：登录用户可新增 / 编辑 / 删除自己的手记，仅作者或管理员可改删
- **认养**：对植物发起认养并填写寄语，可编辑、删除，查看「我的认养」
- **收藏**：一键收藏 / 取消收藏
- **首页 3D 场景**：Sylva Living World 苔藓根须场景（iframe 承载，Three.js 内置），浮卡与统计数字来自数据库
- **后台管理**：植物、科属、手记、认养、收藏 5 个模型，支持照片缩略图、筛选、搜索
- **静态展示站导出**：`python manage.py export_site` 可导出纯只读静态站用于免费托管

## 快速运行

```bash
cd grove_site
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data     # 初始化演示数据（幂等）
python manage.py runserver
```

打开 <http://127.0.0.1:8000/>。演示账号：管理员 `admin / 123456`，普通用户 `yunxi / 123456`、`qinghe / 123456`（仅本地演示用）。

运行测试：`python manage.py test flora`（30 个用例）。

## 仓库结构

```
.
├─ grove_site/                 # Django 项目（后端 + 模板前端 + 静态资源 + 实物照片）
│  ├─ grove/                   # 项目配置
│  ├─ flora/                   # 应用：模型 / 视图 / 表单 / 后台 / 迁移 / 测试 / seed_data
│  ├─ templates/               # 页面模板
│  ├─ static/                  # CSS / JS / 3D 场景资源
│  ├─ media/plants/            # 植物实物照片
│  └─ README.md                # 项目详细文档
└─ docs/
   ├─ 独立站免费部署实测_经验分享.md
   └─ assets/                  # 分享文档引用的实证截图与终端记录
```

## 独立站部署经验分享

`docs/独立站免费部署实测_经验分享.md` 记录了把静态站免费上线的实测经验：为什么静态站更适合曝光（SEO / GEO）、Cloudflare Pages / Netlify / Vercel 三家免费平台怎么选、一条可复现的部署路径（含 OAuth 授权超时、控制台拖拽项目无法转自动部署等真实踩坑），以及免费额度的边界（构建次数、Workers 请求与 CPU 限制、内地访问稳定性等）。文中数据均来自官方页面或本次实测，并附实证截图与终端记录于 `docs/assets/`。

## 素材与许可

首页 3D 场景来自 ThreeUI Community（MIT），Three.js（MIT），实物照片来自 Wikimedia Commons 并在详情页标注作者与协议；详见 [grove_site/README.md](grove_site/README.md) 第 6 节。

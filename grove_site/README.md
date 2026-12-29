# 青岚 Grove · 校园植物图鉴

> Python Web 课程期末个人项目（Django）
>
> 项目主题：**校园植物图鉴与认养平台**。用实拍照片与图鉴档案记录植物形态，用首页的苔藓根须 3D 场景营造氛围，用图鉴手记记录时间，用认养把「看见」变成「守护」。

---

## 1. 快速运行

环境要求：Python 3.10+（开发环境为 Python 3.12.10），无需 Node.js 即可运行（Three.js 运行时与 Sylva 场景资源已内置在 `static/vendor/sylva/`）。

```bash
# 1. 创建并激活虚拟环境（可选）
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 数据库迁移
python manage.py migrate

# 4. 初始化演示数据（幂等，可重复执行）
python manage.py seed_data

# 5. 启动开发服务器
python manage.py runserver
```

打开浏览器访问 <http://127.0.0.1:8000/>。

### 测试账号

| 角色 | 用户名 | 密码 | 说明 |
|---|---|---|---|
| 管理员 | `admin` | `123456` | 可登录 `/admin/` 后台，也可以在前台使用 |
| 普通用户 | `yunxi` | `123456` | 已有 3 条认养记录、3 个收藏 |
| 普通用户 | `qinghe` | `123456` | 已有 2 条认养记录 |

> 如需自行创建管理员：`python manage.py createsuperuser`。
> 以上为课程演示账号，密码为弱密码，仅用于本地演示。

### 运行自动化测试

```bash
python manage.py test flora
```

共 30 个测试用例，覆盖：首页数据与首屏场景引用、列表/搜索/分类、详情（实物照片面板、无 3D 查看器）、注册登录、手记 CRUD 与权限、认养 CRUD、收藏、后台管理、实物照片在列表 / 详情 / 首页浮卡（含避免与精选卡重复用图）/ 后台的展示与无图回退，以及 `export_site` 静态导出（页面、扁平相对链接、写入口清理、资源复制）。

---

## 2. 功能清单（对应课程要求）

| 课程要求 | 实现位置 |
|---|---|
| 用户登录、注册或管理员登录 | `flora/views.py`：`register_view`、`GroveLoginView`、`LogoutView`；`/admin/` 管理员登录 |
| 数据列表展示 | `PlantListView`（`/plants/`，分页 9 条/页）；`AdoptionListView`（`/adoptions/` 我的认养） |
| 数据新增 | 认养创建 `/plants/<id>/adopt/`；图鉴手记 `/notes/new/`；后台新增植物/科属/手记 |
| 数据编辑 | 认养编辑 `/adoptions/<id>/edit/`；手记编辑 `/notes/<id>/edit/`；后台编辑全部数据 |
| 数据删除 | 认养删除 `/adoptions/<id>/delete/`；手记删除 `/notes/<id>/delete/`；均带确认页 |
| 数据查询 / 搜索 | `/plants/?q=关键词`：匹配名称、别名、拉丁学名、简介、描述、科属、校园位置 |
| 详情页面 / 分类展示 | 详情 `/plants/<id>/`（实物照片面板 + 图鉴资料 + 手记 + 同科属邻居）；分类筛选 `?category=蔷薇科` |
| 后台管理 / 权限控制 | Django Admin 注册 5 个模型；手记/认养仅作者本人或管理员可改删（越权返回 404） |
| 媒体文件 / 实物照片 | `Plant.photo`（`ImageField`）+ `MEDIA_ROOT=media/`；后台列表显示缩略图，可在后台更换照片与署名 |

**完整业务流程**：注册/登录 → 首页苔藓根须 3D 场景与精选浮卡 → 浏览图鉴/搜索/筛选 → 查看实物照片与图鉴资料 → 写图鉴手记（可编辑/删除）→ 认养植物并填写寄语（可编辑/删除）→ 收藏 → 管理员在后台维护植物、科属与照片。

---

## 3. Django 技术要求覆盖

1. **项目与应用创建**：`grove` 项目 + `flora` 应用（`grove/settings.py` 已注册 `flora.apps.FloraConfig`）。
2. **URL 路由配置**：`grove/urls.py` → `flora/urls.py`，全部使用命名路由 `flora:*`。
3. **视图函数或类视图**：`HomeView`、`PlantListView`、`PlantDetailView`、`NoteCreateView/UpdateView/DeleteView`、`AdoptionListView/UpdateView/DeleteView`、`GroveLoginView` 等类视图 + `register_view`、`adoption_create`、`toggle_favorite` 函数视图。
4. **模板页面渲染**：`templates/base.html` 继承体系，`templates/flora/` 下 9 个子模板，含 `{% for %}`、`{% if %}`、`{% csrf_token %}` 等。
5. **Model 数据模型设计**：`Category`、`Plant`、`FieldNote`、`Adoption`、`Favorite`，含外键、多对多（经 Favorite）、唯一约束、图片字段（`ImageField`）。
6. **数据库迁移与数据操作**：`flora/migrations/0001_initial.py`、`0002_plant_photo_plant_photo_credit_plant_photo_source.py`、`0003_alter_plant_model_key.py`；`seed_data` 管理命令批量写入数据与照片信息。
7. **Django Admin 后台管理**：`flora/admin.py` 自定义 `list_display`（含照片缩略图）、`list_filter`、`search_fields`、`list_editable`、`autocomplete_fields`、`fieldsets`、`date_hierarchy`。
8. **静态文件配置**：`static/css/grove.css`、`static/js/*.js`、`static/images/*.svg`、`static/vendor/sylva/`（Sylva 苔藓根须场景 iframe 页面与 three.min.js 运行时）；实物照片通过 `MEDIA_URL=/media/` 由 Django 在开发环境托管。

---

## 4. 项目结构

```
grove_site/
├─ manage.py
├─ requirements.txt
├─ README.md
├─ db.sqlite3                  # 已执行迁移并灌入演示数据
├─ media/plants/               # 10 种植物的实物照片（由 seed_data 关联，可在后台替换）
├─ grove/                      # 项目配置目录
│  ├─ settings.py
│  ├─ urls.py
│  ├─ asgi.py / wsgi.py
├─ flora/                      # 应用目录
│  ├─ models.py                # 5 个数据模型
│  ├─ views.py                 # 类视图 + 函数视图
│  ├─ forms.py                 # 注册 / 登录 / 手记 / 认养表单
│  ├─ admin.py                 # 后台配置
│  ├─ urls.py
│  ├─ context_processors.py    # 全站导航科属数据
│  ├─ templatetags/grove_tags.py  # querystring 分页标签
│  ├─ management/commands/seed_data.py
│  ├─ migrations/              # 0001_initial、0002 照片字段、0003 标本形制标签
│  └─ tests.py                 # 30 个自动化测试
├─ templates/
│  ├─ base.html
│  └─ flora/                   # 首页、图鉴、详情、手记、认养、认证模板
└─ static/
   ├─ css/grove.css            # 全站样式（首页墨绿苔藓 + 内页奶油纸感 + 樱粉）
   ├─ js/home.js               # 首页浮卡、统计数字、场景播放/FPS 桥接（数据来自数据库）
   ├─ js/main.js               # Toast、导航滚动
   ├─ vendor/sylva/            # 首页背景 3D 场景（Sylva Living Green，MIT）
   │  ├─ inner-green-scene.html      # 仅场景的 iframe 页面（canvas#scene + #stage + 场景脚本）
   │  ├─ inner-green-assets/         # three.min.js (r149)、lexend-latin.woff2
   │  └─ LICENSE-threeui.txt         # ThreeUI Community MIT 许可证
   └─ images/                  # logo.svg
```

本仓库根目录下还有：

- `docs/独立站免费部署实测_经验分享.md`：独立站免费部署的实测经验分享（平台对比、部署路径、免费额度边界与踩坑记录），配图与实证材料见 `docs/assets/`

---

## 5. 前端 3D 设计说明

- **首页背景 3D 场景（Sylva Living World）**：来自 ThreeUI Community（`MengTo/threeui`，MIT，npm `@designcodeio/threeui@1.2.0`）里的社区版 `SylvaHero` / `SylvaLivingWorldScene`。项目只取 `inner-green-3d.html` 的**场景部分**（`canvas#scene`、`#stage`、主场景脚本与自带的 three.min.js r149），由 `tools/build_sylva_scene.py` 生成独立的 `static/vendor/sylva/inner-green-scene.html`，再由首页首屏用全幅 iframe 承载；ThreeUI 页面自带的导航、英文文案、落地页卡片和液态金属按钮均未使用。场景内容为程序化苔藓根须与拱、蕨类、白色小花、花粉与蝴蝶：开场 scan light 扫描 → 根须与花蕨沿光带生长显形（约 3.4 秒），之后常驻；鼠标移动会让苔藓分开、拖出花粉尾迹，镜头随光标轻微视差。
- **与原布局的结合**：首屏的标题、文案、按钮、右侧两张浮卡、实时统计、播放/暂停按钮、FPS 读数和下方所有区块都保持原有模板与 CSS，改动只在场景层：`.hero-ui` 设 `pointer-events: none` 让光标穿过空白区到达 iframe，文本与浮卡等交互元素单独恢复 `pointer-events: auto`；`home.js` 用 `postMessage` 接通播放按钮（`sylva-pause` 暂停场景时间推进）与每 0.5 秒一次的帧率上报（`sylva-fps` 写回左下角读数）。配色从原暗紫调整为与场景一致的墨绿底（导航、统计条、遮罩同步微调）。
- **场景降级**：场景脚本自带 `prefers-reduced-motion` 分支（直接呈现最终画面）；窗口宽度 ≤900px 时切窄屏取景并降低植物实例数；WebGL 不可用时保留深绿底色与全部 HTML 内容。
- **详情页**：3D 标本查看器已撤除（`specimen-viewer.js`、`flora-models.js`、`grove-scene.js` 与 `vendor/three/` 一并移除）。左侧改为**实物照片面板**（4:3 吸顶展示，署名 / 协议 / 原图授权链接），无照片时显示首字占位面板；右侧保留分类、简介、事实表、图鉴描述与认养 / 收藏 / 写手记入口。之所以不再用 3D：程序化模型难以接近实拍照片的观感，“首页要氛围、详情要真实”。
- **数据库驱动**：首页右侧两张白色浮卡（精选标本、最新手记）与三组统计数字来自 `home_data` JSON（由 Django 视图查询数据库后通过 `json_script` 注入），不是写死的静态内容；详情页照片与署名来自 `Plant.photo / photo_credit / photo_source`。

---

## 6. 素材与第三方说明

- **Sylva Living World 场景（首页背景）**：来自 ThreeUI Community（`MengTo/threeui`，MIT；npm `@designcodeio/threeui@1.2.0`）。只取社区版 Sylva 场景并做了三处小改动：切出纯场景、加 `PAUSED` 开关、每 0.5 秒向父页面上报帧率；随场景分发的 Three.js r149 为 MIT，Lexend 字体为 SIL OFL 1.1。许可证见 `static/vendor/sylva/LICENSE-threeui.txt`。注：作者另有独立仓库 `MengTo/sylva` 声明不授权复用，与 ThreeUI 将 Sylva 作为 Community 组件以 MIT 发布的声明存在出入，本项目以 npm 包内的 MIT LICENSE 与 README 为准并如实注明。
- **img2threejs**：Apache-2.0。前期曾参考其「代码即模型」思路手写过 5 类程序化标本，后因 3D 观感与实物照片差距较大而撤除（相关 JS 已删除），现仅作过程记录，无代码拷贝。
- **实物照片（10 张）**：均来自 Wikimedia Commons，放在 `media/plants/`，详情页标注作者、协议并提供原图链接：

| 植物 | 文件 | 作者 | 协议 | 来源页面 |
|---|---|---|---|---|
| 染井吉野樱 | yoshino.jpg | 掬茶 | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Blossom_of_Prunus_×_yedoensis,_photographed_at_Noshiro_City_Hall_20210408d.jpg> |
| 关山樱 | kanzan.jpg | Radomianin | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Kanzan_cherry_blossoms,_Rostock.jpg> |
| 白玉兰 | magnolia.jpg | Harlock81 | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:Magnolia_denudata_-_Orto_botanico_di_Pisa_-_ramo_fiorito_-_feb_2025.jpg> |
| 垂丝海棠 | halliana.jpg | KENPEI | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Malus_halliana2.jpg> |
| 银杏 | ginkgo.jpg | Luis Miguel Bugallo Sánchez | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:2026._Ginkgo_biloba._Campus_Sur._Compostela._Galiza-3.jpg> |
| 金桂 | jingui.jpg | Laitr Keiows | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Osmanthus_fragrans_(orange_flowers).jpg> |
| 四季桂 | sijigui.jpg | TRỊNH ÁNH NGỌC | CC BY-SA 4.0 | <https://commons.wikimedia.org/wiki/File:Hoa_que_trang.JPG> |
| 红枫 | hongfeng.jpg | Krzysztof Ziarnek, Kenraiz | CC BY 4.0 | <https://commons.wikimedia.org/wiki/File:Acer_palmatum_%27Atropurpureum%27_kz02.jpg> |
| 三角枫 | sanjiaofeng.jpg | Tournasol7 | CC BY-SA 3.0 | <https://commons.wikimedia.org/wiki/File:Acer_buergerianum_automne_foliage.jpg> |
| 荷花 | lotus.jpg | Holger Krisp | CC BY 3.0 | <https://commons.wikimedia.org/wiki/File:Nelumbo-nucifera-lotosblume.jpg> |

- **其余**：`grove.css`、`home.js`、`main.js`、`logo.svg` 与演示植物文案均为本项目原创或手工整理。

---

## 7. 静态展示站导出与部署

课程验收以本 Django 项目为准。对外免费展示时，可用 `export_site` 管理命令把只读页面导出成纯静态站，放到任意静态托管（GitHub Pages / Cloudflare Pages / 对象存储静态网站等）：

```bash
# 在 grove_site/ 下执行，默认输出到项目根目录 dist/
python manage.py export_site
# 也可以指定目录
python manage.py export_site --output ../dist

# 本地预览静态站
cd ../dist && python -m http.server 8080
```

导出内容与处理方式：

- **页面（12 个）**：`index.html`（首页，含 Sylva 3D 场景 iframe 与 `home_data` 浮卡）、`plants.html`（图鉴列表，临时关闭分页输出全部植物）、`plant-<pk>.html`（每株植物详情：实物照片、署名、档案、只读手记与同科属邻居）。
- **资源**：`static/`（样式、脚本、`vendor/sylva/` 场景与 three.min.js）与 `media/`（10 张实物照片）原样复制，页面统一用相对路径，因此托管在子路径或本地 `file://` 都能打开。
- **去写入口**：导出期间挂载 `flora.export_context.static_mode` 上下文，模板隐藏登录 / 注册、写手记、认养、收藏与后台入口；导航与页脚标注「静态展示版」，详情页保留只读说明。
- **本地筛选**：静态列表页没有后端，`static/js/static-export.js` 接管搜索框与科属胶囊，按卡片文本与科属在前端过滤，并把 `?q=` / `?category=` 同步到地址栏（复用 `plants.html?category=蔷薇科` 这类链接）。
- **校验**：命令会对每页检查是否残留 `/static/`、`/media/`、`/plants/...` 等站内绝对路径，以及 `csrfmiddlewaretoken`、`/accounts/`、`/admin/`、`/notes/`、`/adoptions/` 等写入口，命中即报错中止。
- **部署提示**：目录里的 `.nojekyll` 用于 GitHub Pages 跳过 Jekyll 处理；上传整个 `dist/` 即可。导出站是纯只读版本，登录、手记、认养与后台仍以 Django 版为准。
- **已部署演示**：静态展示站已发布到 <https://qinglan-grove.app.workbuddy.host/?sharecode=OEA6P4645F>（首页、图鉴列表本地筛选、10 个植物详情页均可直接访问）。

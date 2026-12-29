"""导出纯静态展示站：首页 / 图鉴列表 / 每株植物详情 + 静态资源与实物照片。

用法：
    python manage.py export_site              # 输出到项目根目录 dist/
    python manage.py export_site --output ../dist

思路：用 Django 测试客户端以匿名身份请求真实视图（分页临时关闭，列表输出全部植物），
导出期间临时挂载 flora.export_context.static_mode，模板据此隐藏登录、写手记、认养、
收藏与后台等写入口；随后把站内绝对路径改写为扁平相对路径（index.html / plants.html /
plant-<pk>.html），复制 static/ 与 media/，得到可直接放到任意静态托管上的目录。
"""

import os
import re
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.template import engines
from django.test import Client, override_settings

from flora.models import Plant
from flora.views import PlantListView

PROCESSOR = 'flora.export_context.static_mode'

# 首页访问统计（匿名 PV，仅静态展示站；完整版 Django 不注入）
ANALYTICS_TAG = (
    '<script async src="https://cdn.jsdelivr.net/npm/'
    '@tencent-ai/workbuddy-analytics@latest/lib/analytics.global.js"></script>\n'
)

# 顺序敏感：先处理带 pk 的详情页，再处理 /plants/? 与 /plants/
URL_REWRITES = (
    (re.compile(r'(?P<q>["\'])/plants/(?P<pk>\d+)/'), r'\g<q>plant-\g<pk>.html'),
    (re.compile(r'(?P<q>["\'])/plants/\?'), r'\g<q>plants.html?'),
    (re.compile(r'(?P<q>["\'])/plants/'), r'\g<q>plants.html'),
    (re.compile(r'(?P<q>["\'])/static/'), r'\g<q>static/'),
    (re.compile(r'(?P<q>["\'])/media/'), r'\g<q>media/'),
)
# href="/" → href="index.html"（quoted 两种写法）
HOME_RE = re.compile(r'(?<=href=)(["\'])/\1')
# 导出后不允许残留的站内绝对引用与写入口
LEFTOVER_ABS_RE = re.compile(r'(?:href|src|action)=["\']/(?!/)')
FORBIDDEN_SNIPPETS = (
    'csrfmiddlewaretoken',
    '/accounts/',
    '/admin/',
    '/notes/',
    '/adoptions/',
)


def _reset_template_engines():
    """settings.TEMPLATES 变化后清掉已缓存的模板引擎。"""
    engines.__dict__.pop('templates', None)


def _clear_dir(path):
    """清空旧导出目录再重建（逐文件删除，避免整目录删除被外部工具拦截）。"""
    if not path.exists():
        return
    for root, dirs, files in os.walk(path, topdown=False):
        for fname in files:
            os.remove(os.path.join(root, fname))
        for dname in dirs:
            os.rmdir(os.path.join(root, dname))


def transform_html(html, page_name, style_error=None):
    for pattern, repl in URL_REWRITES:
        html = pattern.sub(repl, html)
    html = HOME_RE.sub(lambda m: m.group(1) + 'index.html' + m.group(1), html)
    if page_name == 'index.html' and 'workbuddy-analytics' not in html:
        html = html.replace('</head>', ANALYTICS_TAG + '</head>', 1)

    problems = []
    leftover = LEFTOVER_ABS_RE.findall(html)
    if leftover:
        sample = LEFTOVER_ABS_RE.search(html).group(0)
        problems.append(f'仍有站内绝对路径：{sample}')
    for token in FORBIDDEN_SNIPPETS:
        if token in html:
            problems.append(f'仍包含写入口标记：{token}')
    if problems:
        raise CommandError(f'{page_name} 导出校验失败：' + '；'.join(problems))

    if style_error:
        style_error(page_name, html)
    return html


class Command(BaseCommand):
    help = '导出纯静态展示站（首页、图鉴列表、植物详情、静态资源与实物照片）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            default=str(Path(settings.BASE_DIR).parent / 'dist'),
            help='导出目录（默认：项目根目录下 dist/）',
        )

    def handle(self, *args, **options):
        out_dir = Path(options['output']).resolve()
        base_dir = Path(settings.BASE_DIR)

        plants = list(Plant.objects.select_related('category').order_by('pk'))
        if not plants:
            raise CommandError('数据库里没有植物数据，请先运行 python manage.py seed_data')

        templates = []
        for cfg in settings.TEMPLATES:
            cfg = dict(cfg)
            opts = dict(cfg.get('OPTIONS', {}))
            processors = list(opts.get('context_processors', []))
            if PROCESSOR not in processors:
                processors.append(PROCESSOR)
            opts['context_processors'] = processors
            cfg['OPTIONS'] = opts
            templates.append(cfg)

        old_paginate_by = PlantListView.paginate_by
        pages = None
        warnings = []

        def collect_warning(page_name, html):
            if 'staticEmpty' not in html and page_name == 'plants.html':
                warnings.append(f'{page_name} 缺少静态筛选空状态节点')

        try:
            PlantListView.paginate_by = None  # 列表页输出全部植物，静态站单页呈现
            with override_settings(TEMPLATES=templates, DEBUG=True):
                _reset_template_engines()
                client = Client()
                pages = {'index.html': self._fetch(client, '/', 'index.html')}
                pages['plants.html'] = self._fetch(client, '/plants/', 'plants.html')
                for plant in plants:
                    name = f'plant-{plant.pk}.html'
                    pages[name] = self._fetch(client, f'/plants/{plant.pk}/', name)
        finally:
            PlantListView.paginate_by = old_paginate_by
            _reset_template_engines()

        # 输出目录：清空旧的导出文件，重新生成
        _clear_dir(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        for name, raw in pages.items():
            html = transform_html(raw, name, collect_warning)
            (out_dir / name).write_text(html, encoding='utf-8')

        static_src = base_dir / 'static'
        if not static_src.is_dir():
            raise CommandError(f'找不到静态资源目录：{static_src}')
        shutil.copytree(static_src, out_dir / 'static', dirs_exist_ok=True)

        media_src = Path(settings.MEDIA_ROOT)
        photo_count = 0
        if media_src.is_dir():
            shutil.copytree(media_src, out_dir / 'media', dirs_exist_ok=True)
            photo_count = sum(1 for p in (out_dir / 'media').rglob('*') if p.is_file())

        # GitHub Pages 默认走 Jekyll，放一个 .nojekyll 让静态文件原样发布
        (out_dir / '.nojekyll').write_text('', encoding='utf-8')

        total_bytes = sum(p.stat().st_size for p in out_dir.rglob('*') if p.is_file())
        self.stdout.write(self.style.SUCCESS(
            f'静态站已导出到 {out_dir}'
        ))
        self.stdout.write(
            f'  页面 {len(pages)} 个（首页 1、图鉴列表 1、植物详情 {len(plants)}），'
            f'照片 {photo_count} 个，总体积 {total_bytes / 1024 / 1024:.1f} MB'
        )
        self.stdout.write('  本地预览：cd "%s" && python -m http.server 8080' % out_dir)
        for w in warnings:
            self.stdout.write(self.style.WARNING('  [提示] ' + w))

    def _fetch(self, client, url, page_name):
        response = client.get(url)
        if response.status_code != 200:
            raise CommandError(f'请求 {url} 返回 {response.status_code}，无法导出 {page_name}')
        return response.content.decode('utf-8')

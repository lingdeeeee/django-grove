"""青岚 · Grove 校园植物图鉴 —— 数据模型。

模型关系：
    Category (科属) 1 ── n Plant (植物)
    Plant 1 ── n FieldNote (图鉴手记)      Plant 1 ── n Adoption (认养记录)
    User  1 ── n FieldNote / Adoption      User n ── n Plant (Favorite 收藏)
"""

from django.conf import settings
from django.db import models
from django.urls import reverse


class Category(models.Model):
    """植物科属分类，如 蔷薇科、银杏科。"""

    name = models.CharField('科属名称', max_length=40, unique=True)
    latin_name = models.CharField('拉丁科名', max_length=80, blank=True)
    description = models.TextField('科属简介', blank=True)
    accent = models.CharField('主题色', max_length=7, default='#f3c6d3')

    class Meta:
        verbose_name = '科属分类'
        verbose_name_plural = '科属分类'
        ordering = ['name']

    def __str__(self):
        return self.name


class Plant(models.Model):
    """图鉴主体：校园里的一种植物。"""

    MODEL_CHOICES = [
        ('cherry', '樱花枝'),
        ('ginkgo', '银杏叶'),
        ('osmanthus', '桂花枝'),
        ('maple', '红枫叶'),
        ('lotus', '荷花'),
    ]

    name = models.CharField('植物名称', max_length=60)
    alias = models.CharField('别名', max_length=80, blank=True)
    latin_name = models.CharField('拉丁学名', max_length=120)
    category = models.ForeignKey(
        Category, verbose_name='科属', on_delete=models.PROTECT, related_name='plants'
    )
    summary = models.CharField('一句话简介', max_length=160)
    description = models.TextField('详细介绍')
    habitat = models.CharField('生长环境', max_length=120, blank=True)
    flowering = models.CharField('花期 / 观赏期', max_length=60, blank=True)
    location = models.CharField('校园位置', max_length=120, blank=True)
    model_key = models.CharField(
        '标本形制', max_length=20, choices=MODEL_CHOICES, default='cherry',
        help_text='卡片与后台列表上的形状标签（樱花枝 / 银杏叶 / 桂花枝 / 红枫叶 / 荷花）',
    )
    accent = models.CharField('卡片主题色', max_length=7, default='#f3c6d3')
    photo = models.ImageField('实物照片', upload_to='plants/', blank=True, help_text='图鉴卡片与详情页展示的植物实拍照片')
    photo_credit = models.CharField('照片来源', max_length=160, blank=True, help_text='作者 / 来源 / 授权协议')
    photo_source = models.URLField('来源页面', max_length=300, blank=True, help_text='原始图片页面链接，用于署名')
    is_featured = models.BooleanField('首页推荐', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '植物'
        verbose_name_plural = '植物'
        ordering = ['-is_featured', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('flora:plant_detail', args=[self.pk])


class FieldNote(models.Model):
    """图鉴手记：对应首页右侧浮卡里的 Field Note，可增删改查。"""

    plant = models.ForeignKey(
        Plant, verbose_name='所属植物', on_delete=models.CASCADE, related_name='notes'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='记录人', on_delete=models.CASCADE,
        related_name='field_notes',
    )
    title = models.CharField('手记标题', max_length=80)
    content = models.TextField('手记正文')
    created_at = models.DateTimeField('记录时间', auto_now_add=True)
    updated_at = models.DateTimeField('最后修改', auto_now=True)

    class Meta:
        verbose_name = '图鉴手记'
        verbose_name_plural = '图鉴手记'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} · {self.plant.name}'


class Adoption(models.Model):
    """认养记录：普通用户可以创建 / 修改 / 删除自己的认养。"""

    STATUS_CHOICES = [
        ('active', '守护中'),
        ('finished', '已结束'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='认养人', on_delete=models.CASCADE,
        related_name='adoptions',
    )
    plant = models.ForeignKey(
        Plant, verbose_name='认养植物', on_delete=models.CASCADE, related_name='adoptions'
    )
    note = models.CharField('守护寄语', max_length=200, blank=True, default='愿它四季常青。')
    status = models.CharField('状态', max_length=10, choices=STATUS_CHOICES, default='active')
    started_on = models.DateField('开始日期', auto_now_add=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '认养记录'
        verbose_name_plural = '认养记录'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} 认养 {self.plant.name}'


class Favorite(models.Model):
    """用户收藏的植物。"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='用户', on_delete=models.CASCADE,
        related_name='favorites',
    )
    plant = models.ForeignKey(
        Plant, verbose_name='植物', on_delete=models.CASCADE, related_name='favorited_by'
    )
    created_at = models.DateTimeField('收藏时间', auto_now_add=True)

    class Meta:
        verbose_name = '收藏'
        verbose_name_plural = '收藏'
        constraints = [
            models.UniqueConstraint(fields=['user', 'plant'], name='unique_favorite'),
        ]

    def __str__(self):
        return f'{self.user.username} ♥ {self.plant.name}'

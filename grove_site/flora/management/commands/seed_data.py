"""初始化演示数据：python manage.py seed_data

创建演示账号、科属、植物、图鉴手记、认养与收藏，便于课程演示与报告截图。
命令是幂等的：重复执行不会产生重复数据。
"""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from flora.models import Adoption, Category, Favorite, FieldNote, Plant


CATEGORIES = [
    ('蔷薇科', 'Rosaceae', '包含樱、梅、海棠等常见观花乔木，是校园春季的主角。', '#f4c2d2'),
    ('木兰科', 'Magnoliaceae', '花大而先叶开放，多栽培于教学楼与图书馆附近。', '#f7e8ee'),
    ('银杏科', 'Ginkgoaceae', '落叶乔木，秋季叶片金黄，被称为植物界的活化石。', '#e8c56b'),
    ('木樨科', 'Oleaceae', '包含桂花、丁香等，花香浓郁，多作庭园灌木。', '#e9b45e'),
    ('无患子科', 'Sapindaceae', '包含槭属（枫树）等秋季观叶树种。', '#d96a45'),
    ('莲科', 'Nelumbonaceae', '水生草本，夏季开花，是镜湖荷塘的标志性植物。', '#f0a6c0'),
]

PLANTS = [
    {
        'name': '染井吉野樱', 'alias': '东京樱花', 'latin_name': 'Prunus × yedoensis',
        'category': '蔷薇科', 'model_key': 'cherry', 'accent': '#f6c1d3', 'is_featured': True,
        'summary': '校园春天最准时的信号，先花后叶，满树粉白如云。',
        'description': '落叶乔木，树皮灰色，小枝灰褐色。花在 3 月下旬至 4 月上旬成簇开放，直径约 3 厘米，花瓣五枚，初开为淡粉色，盛放时近乎白色。染井吉野是先花后叶的品种，花期短而集中，通常只有七到十天，因此格外值得记录。\n\n它喜光、耐寒，适合种在排水良好、阳光充足的开阔地。樱花大道两侧的这几株已有十余年树龄，每年春季由学生志愿者做花期记录。',
        'habitat': '阳光充足的开阔草地', 'flowering': '3 月下旬 — 4 月上旬', 'location': '樱花大道',
    },
    {
        'name': '关山樱', 'alias': '晚樱', 'latin_name': "Prunus serrulata 'Kanzan'",
        'category': '蔷薇科', 'model_key': 'cherry', 'accent': '#f2a9c4', 'is_featured': False,
        'summary': '重瓣粉红的晚樱，花叶同放，花期比染井吉野晚两周左右。',
        'description': '落叶小乔木，花重瓣，粉红色，花量大，盛开时整条枝条被花朵压弯。关山樱属于晚樱品种，花叶同放，观赏期在 4 月中下旬。\n\n它的花瓣层数多、花期较长，适合靠近建筑种植，在图书馆东侧的玻璃幕墙前形成很好的倒影。',
        'habitat': '建筑南侧背风处', 'flowering': '4 月中下旬', 'location': '图书馆东侧',
    },
    {
        'name': '白玉兰', 'alias': '玉兰', 'latin_name': 'Yulania denudata',
        'category': '木兰科', 'model_key': 'cherry', 'accent': '#f7e8ee', 'is_featured': False,
        'summary': '先花后叶，花朵洁白如杯，早春在枝头静静点亮。',
        'description': '落叶乔木，树皮灰褐色，枝条粗壮。花先叶开放，白色，杯状，直径约 10 厘米，有清香，花期 2—3 月，是校园里最早开放的大型乔木花。\n\n白玉兰喜光、较耐寒，对二氧化硫等气体有一定抗性。行政楼前的两株白玉兰每年都是学生摄影的热门对象。',
        'habitat': '向阳的庭院或草坪', 'flowering': '2 月 — 3 月', 'location': '行政楼前',
    },
    {
        'name': '垂丝海棠', 'alias': '女儿花', 'latin_name': 'Malus halliana',
        'category': '蔷薇科', 'model_key': 'cherry', 'accent': '#f3a9b8', 'is_featured': False,
        'summary': '花梗细长下垂，粉红色花朵像一串小铃铛。',
        'description': '落叶小乔木，花簇生，花梗细长，下垂，花粉红色，常呈半重瓣，花期 3—4 月。秋季结小梨果，紫红色。\n\n垂丝海棠喜欢温暖湿润、阳光充足的环境，适合种在教学楼南侧的草坪边缘。雨后花朵上挂着水珠时最上镜。',
        'habitat': '温暖湿润的草坪边缘', 'flowering': '3 月 — 4 月', 'location': '教学楼南侧',
    },
    {
        'name': '银杏', 'alias': '白果树、公孙树', 'latin_name': 'Ginkgo biloba',
        'category': '银杏科', 'model_key': 'ginkgo', 'accent': '#e8c45c', 'is_featured': True,
        'summary': '扇形的叶片与金黄的秋天，是校园里最容易被认出来的一棵树。',
        'description': '落叶大乔木，树冠圆锥形或宽卵形。叶片扇形，具长柄，上缘有波状缺刻，秋季变为明黄色，11 月中下旬落叶最盛。\n\n银杏雌雄异株，生长缓慢，寿命极长，被称为植物界的“活化石”。银杏林里最早的一批树种植于 1980 年代，每年深秋地面会铺上一层厚厚的金色地毯。',
        'habitat': '土层深厚、排水良好的平地', 'flowering': '观赏期 11 月', 'location': '银杏林',
    },
    {
        'name': '金桂', 'alias': '桂花', 'latin_name': 'Osmanthus fragrans var. thunbergii',
        'category': '木樨科', 'model_key': 'osmanthus', 'accent': '#eab24f', 'is_featured': False,
        'summary': '花朵只有米粒大小，香气却能飘过整条路。',
        'description': '常绿灌木或小乔木，叶对生，革质，椭圆形。花小，金黄色，簇生于叶腋，极香，花期 9—10 月。\n\n金桂喜温暖湿润的气候，不耐严寒。教工食堂旁的一排桂花树每年秋天都会引来很多同学停下脚步——香气是它最容易被记录的特征。',
        'habitat': '温暖湿润、光照充足的地方', 'flowering': '9 月 — 10 月', 'location': '教工食堂旁',
    },
    {
        'name': '四季桂', 'alias': '月月桂', 'latin_name': 'Osmanthus fragrans var. semperflorens',
        'category': '木樨科', 'model_key': 'osmanthus', 'accent': '#e6bd67', 'is_featured': False,
        'summary': '全年零星开花，花量少但香气细长持久。',
        'description': '常绿灌木，树冠圆球形，叶片较薄。全年可零星开花，以秋季和次年春季最集中，花色黄白，香气比金桂淡雅。\n\n四季桂株型紧凑，适合作为校园道路与校史馆入口的点景植物，也是新生最容易在校内认养的一株。',
        'habitat': '排水良好的沙质壤土', 'flowering': '全年零星，春秋较集中', 'location': '校史馆前',
    },
    {
        'name': '红枫', 'alias': '紫叶鸡爪槭', 'latin_name': "Acer palmatum 'Atropurpureum'",
        'category': '无患子科', 'model_key': 'maple', 'accent': '#d4663f', 'is_featured': True,
        'summary': '掌状五裂的叶片，从春到秋都保持着热烈的橙红色。',
        'description': '落叶小乔木，枝条细长，叶片掌状五裂，边缘有细锯齿。红枫品种的叶片在春季即为紫红色，秋季转为橙红或砖红色，观赏期 10—11 月。\n\n它喜光而怕暴晒，夏季强光下叶片容易灼伤。镜湖西岸的几株红枫临水而植，倒映在湖面上，是秋季校园最受欢迎的一处小景。',
        'habitat': '阳光充足、临水或半阴处', 'flowering': '观赏期 10 月 — 11 月', 'location': '镜湖西岸',
    },
    {
        'name': '三角枫', 'alias': '三角槭', 'latin_name': 'Acer buergerianum',
        'category': '无患子科', 'model_key': 'maple', 'accent': '#cf7a3f', 'is_featured': False,
        'summary': '叶形前端三浅裂，树皮片状剥落，秋天由黄转红。',
        'description': '落叶乔木，叶椭圆形至卵形，先端三浅裂，表面深绿色，秋季变黄或橙红。树皮灰褐色，片状剥落。\n\n三角枫适应性强，耐修剪，常被用作行道树。东门步道两侧成列种植，秋季形成一条金橙色的长廊。',
        'habitat': '适应性强，耐修剪', 'flowering': '观赏期 10 月 — 11 月', 'location': '东门步道',
    },
    {
        'name': '荷花', 'alias': '莲、水芙蓉', 'latin_name': 'Nelumbo nucifera',
        'category': '莲科', 'model_key': 'lotus', 'accent': '#f0a6c0', 'is_featured': False,
        'summary': '出淤泥而不染的夏日主角，花朵与圆盾状的叶片一同高出水面。',
        'description': '多年生水生草本植物，根状茎（藕）肥厚，横生于水底泥中。叶盾形，圆形，全缘，高出水面；花单生，粉红色或白色，花瓣多数，花期 6—8 月。\n\n镜湖荷塘位于校园中心，每年夏季是同学散步与写生的去处。荷叶在雨天会接住水珠，风一吹就像撒了一把会滚动的玻璃珠。',
        'habitat': '静水池塘或缓流河段', 'flowering': '6 月 — 8 月', 'location': '镜湖荷塘',
    },
]

# 实物照片：文件位于 media/plants/，来源均为 Wikimedia Commons，协议与作者见 photo_credit
PHOTOS = {
    '染井吉野樱': (
        'plants/yoshino.jpg',
        '照片：掬茶 / Wikimedia Commons / CC BY-SA 4.0',
        'https://commons.wikimedia.org/wiki/File:Blossom_of_Prunus_%C3%97_yedoensis,_photographed_at_Noshiro_City_Hall_20210408d.jpg',
    ),
    '关山樱': (
        'plants/kanzan.jpg',
        '照片：Radomianin / Wikimedia Commons / CC BY-SA 4.0',
        'https://commons.wikimedia.org/wiki/File:Kanzan_cherry_blossoms,_Rostock.jpg',
    ),
    '白玉兰': (
        'plants/magnolia.jpg',
        '照片：Harlock81 / Wikimedia Commons / CC BY 4.0',
        'https://commons.wikimedia.org/wiki/File:Magnolia_denudata_-_Orto_botanico_di_Pisa_-_ramo_fiorito_-_feb_2025.jpg',
    ),
    '垂丝海棠': (
        'plants/halliana.jpg',
        '照片：KENPEI / Wikimedia Commons / CC BY-SA 3.0',
        'https://commons.wikimedia.org/wiki/File:Malus_halliana2.jpg',
    ),
    '银杏': (
        'plants/ginkgo.jpg',
        '照片：Luis Miguel Bugallo Sánchez / Wikimedia Commons / CC BY-SA 4.0',
        'https://commons.wikimedia.org/wiki/File:2026._Ginkgo_biloba._Campus_Sur._Compostela._Galiza-3.jpg',
    ),
    '金桂': (
        'plants/jingui.jpg',
        '照片：Laitr Keiows / Wikimedia Commons / CC BY-SA 3.0',
        'https://commons.wikimedia.org/wiki/File:Osmanthus_fragrans_(orange_flowers).jpg',
    ),
    '四季桂': (
        'plants/sijigui.jpg',
        '照片：TRỊNH ÁNH NGỌC / Wikimedia Commons / CC BY-SA 4.0',
        'https://commons.wikimedia.org/wiki/File:Hoa_que_trang.JPG',
    ),
    '红枫': (
        'plants/hongfeng.jpg',
        '照片：Krzysztof Ziarnek, Kenraiz / Wikimedia Commons / CC BY 4.0',
        'https://commons.wikimedia.org/wiki/File:Acer_palmatum_%27Atropurpureum%27_kz02.jpg',
    ),
    '三角枫': (
        'plants/sanjiaofeng.jpg',
        '照片：Tournasol7 / Wikimedia Commons / CC BY-SA 3.0',
        'https://commons.wikimedia.org/wiki/File:Acer_buergerianum_automne_foliage.jpg',
    ),
    '荷花': (
        'plants/lotus.jpg',
        '照片：Holger Krisp / Wikimedia Commons / CC BY 3.0',
        'https://commons.wikimedia.org/wiki/File:Nelumbo-nucifera-lotosblume.jpg',
    ),
}


NOTES = [
    ('染井吉野樱', '雨后初晴的樱花', '昨晚下了一场小雨，今天清晨去樱花大道，花瓣上还挂着细小的水珠。空气里有一股清甜的木头味，树下的石板路被落花铺成浅粉色。花期已经进入第七天，再过几天就要开始长叶了。', 'yunxi'),
    ('银杏', '银杏林的金色地毯', '十一月中旬的银杏林已经全黄了。站在林子中间往上拍，阳光穿过扇形的叶脉，整棵树像在发光。拣了几片形状完整的叶子夹进笔记本里，想做成标本。', 'qinghe'),
    ('红枫', '镜湖西岸的一抹橙红', '傍晚五点左右，夕阳把红枫照得几乎透明。湖面很静，倒影比树本身更深一些。风一吹，几片叶子落在水面上，像停着的小船。', 'yunxi'),
    ('金桂', '食堂旁的第一阵桂花香', '才九月下旬，教工食堂旁边就已经能闻到桂花了。花小得几乎看不见，得凑到叶腋前去找。那种香甜的味道很霸道，走过去一身都是香的。', 'admin'),
    ('荷花', '荷叶上的玻璃珠', '雨后去看荷塘，荷叶中间积了一汪水，风一吹就滚来滚去，怎么也不掉。几朵粉色的荷花刚开，花瓣尖上的颜色更深一点。', 'yunxi'),
    ('白玉兰', '比春天更早的花', '二月底路过行政楼，白玉兰已经开了。枝头还没有叶子，白色的花像一盏盏小灯。天很蓝的时候拍了一张，感觉整个冬天就这样结束了。', 'qinghe'),
    ('关山樱', '重瓣的晚樱', '别的樱花都谢了，图书馆东侧这几株关山樱才刚开到最盛。花瓣一层叠着一层，枝条都被压弯了。风一吹，花瓣落得比染井吉野还要密。', 'yunxi'),
    ('垂丝海棠', '小铃铛一样的花', '教学楼南边的垂丝海棠开了，花梗细细长长地垂下来，粉色的花一团一团。有一枝伸到了窗边，上课的时候老忍不住往外看。', 'admin'),
    ('四季桂', '校史馆前的四棵小树', '校史馆门口四株四季桂长得不高，秋天开得很密。花瓣带点乳黄色，香味比金桂淡，要走近了才闻得到。适合路过的时候停下来深呼吸几秒。', 'qinghe'),
    ('银杏', '一片叶子的叶脉', '对着光看银杏叶，能看到从叶柄向叶缘放射的细脉，每一根都分叉得清清楚楚。原来“扇形”不是一个简单的圆，里面藏着这么多细细的线条。', 'yunxi'),
]


class Command(BaseCommand):
    help = '初始化青岚 Grove 的演示数据（幂等）'

    def handle(self, *args, **options):
        self._create_users()
        cats = self._create_categories()
        plants = self._create_plants(cats)
        self._create_notes(plants)
        self._create_adoptions(plants)
        self._create_favorites(plants)
        self.stdout.write(self.style.SUCCESS(
            f'演示数据就绪：{len(cats)} 个科属，{len(plants)} 种植物，'
            f'{FieldNote.objects.count()} 篇手记，{Adoption.objects.count()} 条认养。'
        ))

    # ------------------------------------------------------------------ 用户
    def _create_users(self):
        admin, created = User.objects.get_or_create(
            username='admin', defaults={'email': 'admin@example.com', 'is_staff': True, 'is_superuser': True},
        )
        admin.is_staff = True
        admin.is_superuser = True
        admin.email = 'admin@example.com'
        admin.set_password('123456')  # 仅用于课程演示，正式环境请勿使用弱密码
        admin.save()

        for username, email, first, last in [
            ('yunxi', 'yunxi@example.com', '云溪', '同学'),
            ('qinghe', 'qinghe@example.com', '青禾', '同学'),
        ]:
            user, _ = User.objects.get_or_create(username=username, defaults={'email': email, 'first_name': first, 'last_name': last})
            user.set_password('123456')
            user.save()

    # ------------------------------------------------------------------ 科属
    def _create_categories(self):
        cats = {}
        for name, latin, desc, accent in CATEGORIES:
            obj, _ = Category.objects.update_or_create(
                name=name, defaults={'latin_name': latin, 'description': desc, 'accent': accent},
            )
            cats[name] = obj
        return cats

    # ------------------------------------------------------------------ 植物
    def _create_plants(self, cats):
        plants = {}
        for row in PLANTS:
            data = dict(row)
            cat = cats[data.pop('category')]
            photo, credit, source = PHOTOS.get(data['name'], ('', '', ''))
            defaults = {**data, 'category': cat, 'photo': photo, 'photo_credit': credit, 'photo_source': source}
            obj, _ = Plant.objects.update_or_create(name=data['name'], defaults=defaults)
            plants[obj.name] = obj
        return plants

    # ------------------------------------------------------------------ 手记
    def _create_notes(self, plants):
        now = timezone.now()
        for i, (plant_name, title, content, username) in enumerate(NOTES):
            author = User.objects.get(username=username)
            note, created = FieldNote.objects.get_or_create(
                plant=plants[plant_name], title=title,
                defaults={'author': author, 'content': content},
            )
            if created:
                # 错开记录时间，让时间线更自然
                FieldNote.objects.filter(pk=note.pk).update(created_at=now - timedelta(days=i * 3 + 1))

    # ------------------------------------------------------------------ 认养
    def _create_adoptions(self, plants):
        rows = [
            ('yunxi', '染井吉野樱', 'active', '愿你每年春天都开得尽兴，也愿来看你的人越来越多。'),
            ('yunxi', '银杏', 'active', '从今天开始，替我记得秋天该是什么颜色。'),
            ('yunxi', '荷花', 'finished', '谢谢这个夏天，明年再见。'),
            ('qinghe', '红枫', 'active', '希望你四季都红得热烈。'),
            ('qinghe', '垂丝海棠', 'active', '教学楼南侧的风很大，你要好好开花呀。'),
            ('admin', '白玉兰', 'active', '二月底的第一朵花，辛苦了。'),
        ]
        for username, plant_name, status, note in rows:
            user = User.objects.get(username=username)
            if not Adoption.objects.filter(user=user, plant=plants[plant_name], note=note).exists():
                Adoption.objects.create(user=user, plant=plants[plant_name], status=status, note=note)

    # ------------------------------------------------------------------ 收藏
    def _create_favorites(self, plants):
        yunxi = User.objects.get(username='yunxi')
        for name in ['染井吉野樱', '银杏', '红枫']:
            Favorite.objects.get_or_create(user=yunxi, plant=plants[name])
        qinghe = User.objects.get(username='qinghe')
        for name in ['荷花', '白玉兰']:
            Favorite.objects.get_or_create(user=qinghe, plant=plants[name])

"""青岚 Grove 自动化测试：覆盖登录注册、列表搜索、详情、CRUD 与权限。"""

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Adoption, Category, Favorite, FieldNote, Plant


class BaseData(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.rosaceae = Category.objects.create(name='蔷薇科', latin_name='Rosaceae')
        cls.ginkgoaceae = Category.objects.create(name='银杏科', latin_name='Ginkgoaceae')
        cls.cherry = Plant.objects.create(
            name='染井吉野樱', latin_name='Prunus × yedoensis', category=cls.rosaceae,
            summary='春天的信号', description='先花后叶。', model_key='cherry',
            accent='#f6c1d3', is_featured=True, location='樱花大道',
        )
        cls.ginkgo = Plant.objects.create(
            name='银杏', latin_name='Ginkgo biloba', category=cls.ginkgoaceae,
            summary='活化石', description='扇形叶。', model_key='ginkgo',
            accent='#e8c45c', is_featured=False, location='银杏林',
        )
        cls.author = User.objects.create_user('yunxi', password='pass12345')
        cls.other = User.objects.create_user('other', password='pass12345')
        cls.note = FieldNote.objects.create(
            plant=cls.cherry, author=cls.author, title='雨后初晴的樱花', content='花瓣上还挂着水珠。',
        )


class HomeAndListTests(BaseData):
    def test_home_page_renders_with_data(self):
        resp = self.client.get(reverse('flora:home'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Step into')
        self.assertEqual(resp.context['stats']['species'], 2)
        self.assertIn('home_data', resp.context)

    def test_list_page_and_search(self):
        url = reverse('flora:plant_list')
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get(url), '染井吉野樱')

        resp = self.client.get(url, {'q': '银杏'})
        self.assertContains(resp, '银杏')
        self.assertNotContains(resp, '染井吉野樱')

        resp = self.client.get(url, {'q': '不存在的植物'})
        self.assertContains(resp, '没有找到')

    def test_list_filter_by_category(self):
        resp = self.client.get(reverse('flora:plant_list'), {'category': '蔷薇科'})
        self.assertContains(resp, '染井吉野樱')
        self.assertNotContains(resp, '银杏 ')


class DetailTests(BaseData):
    def test_detail_page_shows_plant_and_notes(self):
        resp = self.client.get(reverse('flora:plant_detail', args=[self.cherry.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '染井吉野樱')
        self.assertContains(resp, '雨后初晴的樱花')
        # 详情页不再有 3D 查看器：无照片时展示占位面板
        self.assertContains(resp, 'photo-empty')
        self.assertNotContains(resp, 'specimen-canvas')

    def test_detail_404_for_missing_plant(self):
        resp = self.client.get(reverse('flora:plant_detail', args=[99999]))
        self.assertEqual(resp.status_code, 404)


class AuthTests(BaseData):
    def test_register_creates_and_logs_in_user(self):
        resp = self.client.post(reverse('flora:register'), {
            'username': 'newgrove', 'email': 'new@example.com',
            'password1': 'Grove!2026spring', 'password2': 'Grove!2026spring',
        }, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username='newgrove').exists())
        self.assertEqual(resp.context['user'].username, 'newgrove')

    def test_login_and_logout(self):
        login = self.client.post(reverse('flora:login'), {'username': 'yunxi', 'password': 'pass12345'})
        self.assertEqual(login.status_code, 302)
        self.assertEqual(login.url, reverse('flora:home'))
        self.client.post(reverse('flora:logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_wrong_password_rejected(self):
        resp = self.client.post(reverse('flora:login'), {'username': 'yunxi', 'password': 'wrong'})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '用户名或密码不正确')

    def test_adoption_requires_login(self):
        resp = self.client.post(reverse('flora:adoption_create', args=[self.cherry.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('flora:login'), resp.url)


class NoteCrudTests(BaseData):
    def setUp(self):
        self.client.login(username='yunxi', password='pass12345')

    def test_create_note(self):
        resp = self.client.post(reverse('flora:note_create'), {
            'plant': self.cherry.pk, 'title': '新海诚式的黄昏', 'content': '傍晚的樱花是橘粉色的。',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(FieldNote.objects.filter(title='新海诚式的黄昏', author__username='yunxi').exists())

    def test_update_own_note(self):
        resp = self.client.post(reverse('flora:note_update', args=[self.note.pk]), {
            'plant': self.cherry.pk, 'title': '雨后初晴的樱花（修订）', 'content': '补充：空气里有木头味。',
        })
        self.assertEqual(resp.status_code, 302)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, '雨后初晴的樱花（修订）')

    def test_cannot_edit_others_note(self):
        self.client.logout()
        self.client.login(username='other', password='pass12345')
        resp = self.client.get(reverse('flora:note_update', args=[self.note.pk]))
        self.assertEqual(resp.status_code, 404)

    def test_delete_own_note(self):
        resp = self.client.post(reverse('flora:note_delete', args=[self.note.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(FieldNote.objects.filter(pk=self.note.pk).exists())


class AdoptionCrudTests(BaseData):
    def setUp(self):
        self.client.login(username='yunxi', password='pass12345')

    def test_create_adoption(self):
        resp = self.client.post(reverse('flora:adoption_create', args=[self.ginkgo.pk]), {'note': '秋天见。'})
        self.assertEqual(resp.status_code, 302)
        adoption = Adoption.objects.get(user__username='yunxi', plant=self.ginkgo)
        self.assertEqual(adoption.note, '秋天见。')
        self.assertEqual(adoption.status, 'active')

    def test_duplicate_active_adoption_redirects_with_hint(self):
        Adoption.objects.create(user=self.author, plant=self.cherry, note='第一次')
        resp = self.client.post(reverse('flora:adoption_create', args=[self.cherry.pk]), {'note': '第二次'}, follow=True)
        self.assertContains(resp, '你已经在守护')
        self.assertEqual(Adoption.objects.filter(user=self.author, plant=self.cherry).count(), 1)

    def test_update_and_delete_own_adoption(self):
        adoption = Adoption.objects.create(user=self.author, plant=self.ginkgo, note='旧寄语')
        resp = self.client.post(reverse('flora:adoption_update', args=[adoption.pk]), {
            'note': '新寄语', 'status': 'finished',
        })
        self.assertEqual(resp.status_code, 302)
        adoption.refresh_from_db()
        self.assertEqual(adoption.note, '新寄语')
        self.assertEqual(adoption.status, 'finished')

        resp = self.client.post(reverse('flora:adoption_delete', args=[adoption.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Adoption.objects.filter(pk=adoption.pk).exists())

    def test_my_adoptions_only_lists_own(self):
        Adoption.objects.create(user=self.author, plant=self.ginkgo, note='我的')
        Adoption.objects.create(user=self.other, plant=self.cherry, note='别人的')
        resp = self.client.get(reverse('flora:adoption_list'))
        self.assertContains(resp, '我的')
        self.assertNotContains(resp, '别人的')


class FavoriteTests(BaseData):
    def test_toggle_favorite(self):
        self.client.login(username='yunxi', password='pass12345')
        url = reverse('flora:toggle_favorite', args=[self.cherry.pk])
        self.client.post(url)
        self.assertTrue(Favorite.objects.filter(user=self.author, plant=self.cherry).exists())
        self.client.post(url)
        self.assertFalse(Favorite.objects.filter(user=self.author, plant=self.cherry).exists())

    def test_favorite_requires_login(self):
        resp = self.client.post(reverse('flora:toggle_favorite', args=[self.cherry.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse('flora:login'), resp.url)


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser('admin', 'admin@example.com', '123456')
        cls.cat = Category.objects.create(name='银杏科')
        cls.plant = Plant.objects.create(
            name='银杏', latin_name='Ginkgo biloba', category=cls.cat,
            summary='活化石', description='扇形叶。',
        )

    def test_admin_pages_accessible(self):
        self.client.force_login(self.admin)
        for name in ['admin:index', 'admin:flora_plant_changelist', 'admin:flora_category_changelist',
                     'admin:flora_fieldnote_changelist', 'admin:flora_adoption_changelist',
                     'admin:flora_favorite_changelist']:
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 200, name)

    def test_admin_add_plant(self):
        self.client.force_login(self.admin)
        resp = self.client.post(reverse('admin:flora_plant_add'), {
            'name': '荷花', 'latin_name': 'Nelumbo nucifera', 'category': self.cat.pk,
            'summary': '夏日主角', 'description': '水生草本。', 'model_key': 'lotus',
            'accent': '#f0a6c0', 'alias': '', 'habitat': '', 'flowering': '', 'location': '',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Plant.objects.filter(name='荷花').exists())


class PhotoTests(BaseData):
    def test_plant_without_photo_falls_back_to_glyph_cover(self):
        resp = self.client.get(reverse('flora:plant_list'))
        self.assertContains(resp, 'plant-glyph')
        self.assertNotContains(resp, 'detail-photo')
        detail = self.client.get(reverse('flora:plant_detail', args=[self.cherry.pk]))
        self.assertContains(detail, 'photo-empty')
        self.assertNotContains(detail, 'detail-photo')

    def test_photo_shows_on_list_detail_and_home(self):
        Plant.objects.filter(pk=self.cherry.pk).update(
            photo='plants/cherry.jpg',
            photo_credit='照片：测试作者 / Wikimedia Commons / CC BY-SA 4.0',
            photo_source='https://commons.wikimedia.org/wiki/File:Example.jpg',
        )
        self.cherry.refresh_from_db()
        list_resp = self.client.get(reverse('flora:plant_list'))
        self.assertContains(list_resp, '/media/plants/cherry.jpg')
        self.assertContains(list_resp, 'plant-card-cover has-photo')

        detail_resp = self.client.get(reverse('flora:plant_detail', args=[self.cherry.pk]))
        self.assertContains(detail_resp, 'detail-photo')
        self.assertContains(detail_resp, '照片：测试作者 / Wikimedia Commons / CC BY-SA 4.0')
        self.assertContains(detail_resp, '查看原图与授权')
        self.assertEqual(detail_resp.context['plant'].photo.name, 'plants/cherry.jpg')

        home_resp = self.client.get(reverse('flora:home'))
        self.assertContains(home_resp, '/media/plants/cherry.jpg')
        self.assertEqual(home_resp.context['home_data']['featured'][0]['photo'], '/media/plants/cherry.jpg')
        note_data = home_resp.context['home_data']['notes'][0]
        self.assertEqual(note_data['photo'], '/media/plants/cherry.jpg')

    def test_home_note_without_photo_keeps_gradient_cover(self):
        resp = self.client.get(reverse('flora:home'))
        self.assertEqual(resp.context['home_data']['notes'][0]['photo'], '')
        self.assertContains(resp, 'card-cover cover-b')

    def test_home_note_card_avoids_same_photo_as_featured(self):
        from datetime import timedelta
        from django.utils import timezone

        Plant.objects.filter(pk=self.cherry.pk).update(photo='plants/cherry.jpg')
        Plant.objects.filter(pk=self.ginkgo.pk).update(photo='plants/ginkgo.jpg')
        ginkgo_note = FieldNote.objects.create(
            plant=self.ginkgo, author=self.author, title='银杏林的金色地毯', content='落叶铺了满地。')
        now = timezone.now()
        FieldNote.objects.filter(pk=ginkgo_note.pk).update(created_at=now - timedelta(days=1))
        FieldNote.objects.filter(pk=self.note.pk).update(created_at=now)  # 樱花手记才是最新
        resp = self.client.get(reverse('flora:home'))
        notes = resp.context['home_data']['notes']
        # 精选标本是染井吉野樱，最新手记也是樱花 → 浮卡改用银杏手记的封面
        self.assertEqual(notes[0]['plant'], '银杏')
        self.assertEqual(notes[0]['photo'], '/media/plants/ginkgo.jpg')
        self.assertContains(resp, '/media/plants/cherry.jpg')  # 精选卡仍是樱花图
        # “最近的手记”列表顺序不受影响，仍按时间倒序
        self.assertEqual(resp.context['latest_notes'][0].plant_id, self.cherry.pk)

    def test_admin_shows_photo_preview(self):
        admin = User.objects.create_superuser('admin2', 'admin2@example.com', '123456')
        Plant.objects.filter(pk=self.cherry.pk).update(photo='plants/cherry.jpg')
        self.client.force_login(admin)
        resp = self.client.get(reverse('admin:flora_plant_changelist'))
        self.assertContains(resp, '/media/plants/cherry.jpg')
        self.assertContains(resp, 'photo_preview')


class HeroSceneTests(BaseData):
    """首页首屏背景为 Sylva 苔藓根须 3D 场景（iframe），详情页撤掉 3D 查看器。"""

    def test_home_hero_uses_sylva_scene_iframe(self):
        resp = self.client.get(reverse('flora:home'))
        self.assertContains(resp, 'vendor/sylva/inner-green-scene.html')
        self.assertContains(resp, 'id="sylvaScene"')
        self.assertContains(resp, 'class="hero-scene"')
        self.assertContains(resp, 'id="heroPlay"')      # 播放/暂停按钮仍在，由 home.js 桥接
        self.assertNotContains(resp, 'grove-canvas')     # 旧自建樱花场景已移除
        self.assertNotContains(resp, 'grove-scene.js')
        self.assertNotContains(resp, 'hero-fallback')

    def test_detail_page_has_no_3d_viewer(self):
        resp = self.client.get(reverse('flora:plant_detail', args=[self.cherry.pk]))
        self.assertNotContains(resp, 'specimen-canvas')
        self.assertNotContains(resp, 'specimen-viewer.js')
        self.assertNotContains(resp, 'viewer-data')
        self.assertNotContains(resp, 'PROCEDURAL THREE.JS')
        self.assertNotIn('viewer_data', resp.context)


class ExportSiteTests(BaseData):
    """export_site 管理命令：导出只读静态展示站并清理写入口。"""

    def _export(self):
        import io
        import shutil
        import tempfile
        from pathlib import Path

        from django.core.management import call_command

        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        media_src = tmp / 'media_src'
        (media_src / 'plants').mkdir(parents=True)
        (media_src / 'plants' / 'demo.jpg').write_bytes(b'\xff\xd8\xff\xd9')
        with override_settings(MEDIA_ROOT=media_src):
            call_command('export_site', output=str(tmp / 'dist'), stdout=io.StringIO())
        return tmp / 'dist'

    def test_export_pages_links_and_assets(self):
        out = self._export()
        for name in ('index.html', 'plants.html', f'plant-{self.cherry.pk}.html', f'plant-{self.ginkgo.pk}.html'):
            self.assertTrue((out / name).is_file(), name)
        self.assertTrue((out / 'static' / 'js' / 'static-export.js').is_file())
        self.assertTrue((out / 'media' / 'plants' / 'demo.jpg').is_file())
        self.assertTrue((out / '.nojekyll').is_file())

        for name in ('index.html', 'plants.html', f'plant-{self.cherry.pk}.html'):
            html = (out / name).read_text(encoding='utf-8')
            self.assertNotIn('/static/', html, name)
            self.assertNotIn('/media/', html, name)
            self.assertNotIn('"/plants/', html, name)
            self.assertNotIn('href="/', html, name)
            self.assertNotIn('/accounts/', html, name)
            self.assertNotIn('/admin/', html, name)
            self.assertNotIn('csrfmiddlewaretoken', html, name)
            self.assertNotIn('/notes/', html, name)
            self.assertNotIn('/adoptions/', html, name)

        index = (out / 'index.html').read_text(encoding='utf-8')
        self.assertIn('href="plants.html"', index)
        self.assertIn(f'href="plant-{self.cherry.pk}.html"', index)
        self.assertIn('src="static/vendor/sylva/inner-green-scene.html"', index)
        self.assertIn('静态展示版', index)

        listing = (out / 'plants.html').read_text(encoding='utf-8')
        self.assertIn('data-static-filter', listing)
        self.assertIn('id="staticEmpty"', listing)
        self.assertEqual(listing.count('class="plant-card"'), 2)  # 不分页，全部输出
        self.assertNotIn('class="pagination"', listing)

        detail = (out / f'plant-{self.cherry.pk}.html').read_text(encoding='utf-8')
        self.assertIn('静态展示版仅展示图鉴', detail)
        self.assertNotIn('认养这株植物', detail)
        self.assertNotIn('写一篇手记', detail)
        self.assertIn('雨后初晴的樱花', detail)  # 手记仍只读展示

    def test_normal_pages_still_have_login_entries(self):
        """未挂载静态导出上下文时，正常页面仍保留登录入口。"""
        resp = self.client.get(reverse('flora:home'))
        self.assertContains(resp, 'accounts/login')
        self.assertNotContains(resp, '静态展示版')

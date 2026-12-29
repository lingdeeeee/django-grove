"""青岚 · Grove 视图层。

覆盖课程要求：登录 / 注册 / 管理员登录、列表、分类、详情、搜索、
新增、编辑、删除（认养记录与图鉴手记），以及收藏、首页数据注入。
"""

import json

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.db.models import Count, Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from .forms import (
    AdoptionEditForm,
    AdoptionForm,
    FieldNoteForm,
    GroveLoginForm,
    RegisterForm,
)
from .models import Adoption, Category, Favorite, FieldNote, Plant


# ---------------------------------------------------------------- 首页
class HomeView(TemplateView):
    """Grove 风格首页：数据全部来自数据库，通过 JSON 注入给首屏叠加层；
    背景 3D 场景由 static/vendor/sylva 下的苔藓根须世界（iframe）承载。"""

    template_name = 'flora/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        featured = list(
            Plant.objects.filter(is_featured=True).select_related('category')[:3]
        )
        notes = list(
            FieldNote.objects.select_related('plant', 'author')[:4]
        )
        stats = {
            'species': Plant.objects.count(),
            'families': Category.objects.count(),
            'adoptions': Adoption.objects.filter(status='active').count(),
            'adopted_species': Adoption.objects.filter(status='active')
            .values('plant').distinct().count(),
            'notes': FieldNote.objects.count(),
        }
        ctx['stats'] = stats
        ctx['featured_plants'] = featured
        ctx['latest_notes'] = notes
        # 首页浮卡只展示一篇手记：如果最新手记和精选标本是同一株植物，
        # 就换用另一株植物的手记，避免两张浮卡摆在一起时用同一张实拍照片。
        float_note = notes[0] if notes else None
        if float_note and featured and float_note.plant_id == featured[0].pk:
            alt = next(
                (n for n in notes[1:] if n.plant_id != featured[0].pk and n.plant.photo),
                None,
            )
            if alt is not None:
                float_note = alt
        card_notes = (
            [float_note] + [n for n in notes if float_note and n.pk != float_note.pk]
            if float_note else []
        )
        ctx['home_data'] = {
            'stats': stats,
            'featured': [
                {
                    'id': p.pk,
                    'name': p.name,
                    'alias': p.alias,
                    'latin': p.latin_name,
                    'family': p.category.name,
                    'summary': p.summary,
                    'accent': p.accent,
                    'photo': p.photo.url if p.photo else '',
                    'url': p.get_absolute_url(),
                }
                for p in featured
            ],
            'notes': [
                {
                    'id': n.pk,
                    'title': n.title,
                    'excerpt': n.content[:76] + ('…' if len(n.content) > 76 else ''),
                    'plant': n.plant.name,
                    'photo': n.plant.photo.url if n.plant.photo else '',
                    'author': n.author.username,
                    'date': n.created_at.strftime('%Y.%m.%d'),
                    'url': reverse('flora:plant_detail', args=[n.plant_id]) + f'#note-{n.pk}',
                }
                for n in card_notes
            ],
        }
        return ctx


# ---------------------------------------------------------------- 图鉴列表 / 详情
class PlantListView(ListView):
    """数据列表展示 + 分类筛选 + 关键词搜索 + 分页。"""

    model = Plant
    template_name = 'flora/plant_list.html'
    context_object_name = 'plants'
    paginate_by = 9

    def get_queryset(self):
        qs = Plant.objects.select_related('category').annotate(note_count=Count('notes')).order_by('-is_featured', 'name')
        q = self.request.GET.get('q', '').strip()
        cat = self.request.GET.get('category', '').strip()
        if q:
            qs = qs.filter(
                Q(name__icontains=q) | Q(alias__icontains=q) | Q(latin_name__icontains=q)
                | Q(summary__icontains=q) | Q(description__icontains=q)
                | Q(category__name__icontains=q) | Q(location__icontains=q)
            )
        if cat:
            qs = qs.filter(category__name=cat) if not cat.isdigit() else qs.filter(category_id=int(cat))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '').strip()
        ctx['current_category'] = self.request.GET.get('category', '').strip()
        ctx['categories'] = Category.objects.annotate(total=Count('plants'))
        ctx['total_count'] = self.get_queryset().count()
        return ctx


class PlantDetailView(DetailView):
    """详情页面：实物照片、图鉴手记列表、认养与收藏入口。"""

    model = Plant
    template_name = 'flora/plant_detail.html'
    context_object_name = 'plant'

    def get_queryset(self):
        return Plant.objects.select_related('category')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        plant = self.object
        ctx['notes'] = plant.notes.select_related('author')
        ctx['active_adoptions'] = plant.adoptions.filter(status='active').count()
        ctx['related'] = (
            Plant.objects.filter(category=plant.category).exclude(pk=plant.pk)
            .select_related('category')[:3]
        )
        is_fav = False
        if self.request.user.is_authenticated:
            is_fav = Favorite.objects.filter(user=self.request.user, plant=plant).exists()
        ctx['is_favorited'] = is_fav
        return ctx


# ---------------------------------------------------------------- 注册 / 登录
def register_view(request):
    if request.user.is_authenticated:
        return redirect('flora:home')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'欢迎加入青岚，{user.username}！')
        return redirect(request.GET.get('next') or 'flora:home')
    return render(request, 'flora/auth/register.html', {'form': form})


class GroveLoginView(LoginView):
    template_name = 'flora/auth/login.html'
    authentication_form = GroveLoginForm
    redirect_authenticated_user = True


# ---------------------------------------------------------------- 图鉴手记 CRUD
class NoteCreateView(LoginRequiredMixin, CreateView):
    model = FieldNote
    form_class = FieldNoteForm
    template_name = 'flora/notes/form.html'

    def get_initial(self):
        initial = super().get_initial()
        plant_id = self.request.GET.get('plant')
        if plant_id and plant_id.isdigit():
            initial['plant'] = int(plant_id)
        return initial

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, '手记已发布，感谢你为这片林子留下记录。')
        return response

    def get_success_url(self):
        return reverse('flora:plant_detail', args=[self.object.plant_id]) + '#notes'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_mode'] = 'create'
        ctx['page_title'] = '写一篇图鉴手记'
        return ctx


class NoteUpdateView(LoginRequiredMixin, UpdateView):
    model = FieldNote
    form_class = FieldNoteForm
    template_name = 'flora/notes/form.html'

    def get_queryset(self):
        qs = FieldNote.objects.select_related('plant')
        if self.request.user.is_staff:
            return qs
        return qs.filter(author=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, '手记已更新。')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('flora:plant_detail', args=[self.object.plant_id]) + '#notes'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_mode'] = 'update'
        ctx['page_title'] = '编辑图鉴手记'
        return ctx


class NoteDeleteView(LoginRequiredMixin, DeleteView):
    model = FieldNote
    template_name = 'flora/notes/confirm_delete.html'
    context_object_name = 'note'

    def get_queryset(self):
        qs = FieldNote.objects.select_related('plant')
        if self.request.user.is_staff:
            return qs
        return qs.filter(author=self.request.user)

    def get_success_url(self):
        messages.success(self.request, '手记已删除。')
        return reverse('flora:plant_detail', args=[self.object.plant_id])


# ---------------------------------------------------------------- 认养 CRUD
@login_required
def adoption_create(request, plant_id):
    plant = get_object_or_404(Plant, pk=plant_id)
    if Adoption.objects.filter(user=request.user, plant=plant, status='active').exists():
        messages.info(request, f'你已经在守护「{plant.name}」了，可以在「我的认养」里修改寄语。')
        return redirect(plant)
    form = AdoptionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        adoption = form.save(commit=False)
        adoption.user = request.user
        adoption.plant = plant
        adoption.save()
        messages.success(request, f'认养成功！从今天起，你也是「{plant.name}」的守护人。')
        return redirect('flora:adoption_list')
    return render(request, 'flora/adoptions/form.html', {
        'form': form, 'plant': plant, 'page_mode': 'create',
    })


class AdoptionListView(LoginRequiredMixin, ListView):
    """数据列表（我的认养），支持增删改查中的“查”。"""

    template_name = 'flora/adoptions/list.html'
    context_object_name = 'adoptions'

    def get_queryset(self):
        return self.request.user.adoptions.select_related('plant', 'plant__category')


class AdoptionUpdateView(LoginRequiredMixin, UpdateView):
    form_class = AdoptionEditForm
    template_name = 'flora/adoptions/form.html'
    context_object_name = 'adoption'

    def get_queryset(self):
        return Adoption.objects.filter(user=self.request.user).select_related('plant')

    def form_valid(self, form):
        messages.success(self.request, '认养信息已更新。')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('flora:adoption_list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_mode'] = 'update'
        ctx['plant'] = self.object.plant
        return ctx


class AdoptionDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'flora/adoptions/confirm_delete.html'
    context_object_name = 'adoption'
    success_url = reverse_lazy('flora:adoption_list')

    def get_queryset(self):
        return Adoption.objects.filter(user=self.request.user).select_related('plant')

    def form_valid(self, form):
        messages.success(self.request, f'已结束对「{self.object.plant.name}」的认养。')
        return super().form_valid(form)


# ---------------------------------------------------------------- 收藏
@login_required
@require_POST
def toggle_favorite(request, plant_id):
    plant = get_object_or_404(Plant, pk=plant_id)
    fav, created = Favorite.objects.get_or_create(user=request.user, plant=plant)
    if created:
        messages.success(request, f'已收藏「{plant.name}」。')
    else:
        fav.delete()
        messages.info(request, f'已取消收藏「{plant.name}」。')
    next_url = request.POST.get('next') or plant.get_absolute_url()
    if not next_url.startswith('/'):
        next_url = plant.get_absolute_url()
    return HttpResponseRedirect(next_url)

from django.urls import path
from django.contrib.auth.views import LogoutView

from . import views

app_name = 'flora'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),

    # 图鉴：列表 / 分类 / 搜索 / 详情
    path('plants/', views.PlantListView.as_view(), name='plant_list'),
    path('plants/<int:pk>/', views.PlantDetailView.as_view(), name='plant_detail'),

    # 用户认证
    path('accounts/register/', views.register_view, name='register'),
    path('accounts/login/', views.GroveLoginView.as_view(), name='login'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),

    # 图鉴手记：新增 / 编辑 / 删除
    path('notes/new/', views.NoteCreateView.as_view(), name='note_create'),
    path('notes/<int:pk>/edit/', views.NoteUpdateView.as_view(), name='note_update'),
    path('notes/<int:pk>/delete/', views.NoteDeleteView.as_view(), name='note_delete'),

    # 认养记录：我的认养 / 新增 / 编辑 / 删除
    path('adoptions/', views.AdoptionListView.as_view(), name='adoption_list'),
    path('plants/<int:plant_id>/adopt/', views.adoption_create, name='adoption_create'),
    path('adoptions/<int:pk>/edit/', views.AdoptionUpdateView.as_view(), name='adoption_update'),
    path('adoptions/<int:pk>/delete/', views.AdoptionDeleteView.as_view(), name='adoption_delete'),

    # 收藏
    path('plants/<int:plant_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
]

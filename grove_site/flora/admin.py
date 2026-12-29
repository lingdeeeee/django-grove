from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Plant, FieldNote, Adoption, Favorite

admin.site.site_header = '青岚 Grove · 植物图鉴后台'
admin.site.site_title = '青岚后台'
admin.site.index_title = '校园植物数据管理'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'latin_name', 'plant_count', 'accent')
    search_fields = ('name', 'latin_name')
    list_editable = ('accent',)

    @admin.display(description='植物数')
    def plant_count(self, obj):
        return obj.plants.count()


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ('photo_preview', 'name', 'category', 'latin_name', 'model_key', 'location', 'is_featured', 'updated_at')
    list_display_links = ('photo_preview', 'name')
    list_filter = ('category', 'model_key', 'is_featured')
    search_fields = ('name', 'alias', 'latin_name', 'description', 'location')
    list_editable = ('is_featured', 'model_key')
    autocomplete_fields = ('category',)
    fieldsets = (
        ('基本信息', {'fields': (('name', 'alias'), 'latin_name', 'category', 'summary')}),
        ('图鉴内容', {'fields': ('description', ('habitat', 'flowering'), 'location', ('photo', 'photo_credit', 'photo_source'))}),
        ('展示设置', {'fields': (('model_key', 'accent'), 'is_featured')}),
    )

    @admin.display(description='实物图')
    def photo_preview(self, obj):
        if not obj.photo:
            return '—'
        return format_html(
            '<img src="{}" alt="" style="height:46px;width:70px;object-fit:cover;border-radius:6px;display:block;">',
            obj.photo.url,
        )


@admin.register(FieldNote)
class FieldNoteAdmin(admin.ModelAdmin):
    list_display = ('title', 'plant', 'author', 'created_at', 'updated_at')
    list_filter = ('plant', 'author', 'created_at')
    search_fields = ('title', 'content', 'plant__name')
    autocomplete_fields = ('plant', 'author')
    date_hierarchy = 'created_at'


@admin.register(Adoption)
class AdoptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plant', 'status', 'started_on', 'note')
    list_filter = ('status', 'started_on', 'plant')
    search_fields = ('user__username', 'plant__name', 'note')
    autocomplete_fields = ('user', 'plant')
    list_editable = ('status',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'plant', 'created_at')
    search_fields = ('user__username', 'plant__name')
    autocomplete_fields = ('user', 'plant')

from .models import Category


def grove_nav(request):
    """所有模板共享的导航数据：科属分类列表。"""
    return {
        'nav_categories': Category.objects.all(),
    }

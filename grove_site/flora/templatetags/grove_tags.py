from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def querystring(context, **kwargs):
    """在保留当前查询参数的前提下修改部分参数，用于分页与筛选链接。"""
    request = context.get('request')
    params = request.GET.copy() if request else {}
    for key, value in kwargs.items():
        if value is None or value == '':
            params.pop(key, None)
        else:
            params[key] = value
    params.pop('page', None) if 'page' not in kwargs else None
    encoded = params.urlencode() if hasattr(params, 'urlencode') else ''
    return f'?{encoded}' if encoded else ''


@register.filter
def add_class(value, css):
    """给表单控件追加 class（用于服务端渲染的小工具）。"""
    try:
        return value.as_widget(attrs={'class': css})
    except Exception:
        return value

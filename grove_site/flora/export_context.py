"""静态导出期间挂载的模板上下文。

只在 ``manage.py export_site`` 运行时临时加入 TEMPLATES 的 context_processors，
让模板用 ``static_export`` 分支隐藏登录、写手记、认养、收藏与后台等写入口；
正常请求不挂载该处理器，因此 ``static_export`` 为假，页面与测试行为不变。
"""


def static_mode(request):
    return {'static_export': True}

# 只导出函数 不再维护注册表

from .search_tool import search_web
from .weather_tool import get_weather

__all__=["search_web","get_weather"]
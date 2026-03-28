import requests

def get_weather(city: str) -> str:
    """
    通过调用 xttr.in API 查询真实的天气信息。
    """
    # API端点 请求JSON格式的数据
    url = f"https://wttr.in/{city}?format=j1"

    try:
        # 发起网络请求，增加 timeout 防止一直等待
        response = requests.get(url, timeout=10)
        # 检查响应状态码是否为200
        response.raise_for_status()
        
        # 解析返回的JSON数据
        resp_json = response.json()
        # wttr.in 的 JSON 数据被包裹在 "data" 层下
        data = resp_json.get("data", resp_json)

        # 提取当前天气状况
        current_condition = data['current_condition'][0]
        weather_desc = current_condition['weatherDesc'][0]['value']
        temp_c = current_condition['temp_C']

        # 格式化成自然语言返回
        return f"{city}当天的天气：{weather_desc}, 气温{temp_c}摄氏度"

    except requests.exceptions.RequestException as e:
        # 处理网络错误
        return f"错误：查询天气时遇到网络问题~ {e}"
    except (KeyError,IndexError) as e:
        # 处理数据解析错误
        return f"错误:解析天气数据失败，可能是城市名称无效~ {e}"
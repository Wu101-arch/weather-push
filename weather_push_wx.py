#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日天气微信推送脚本（丁总定制版 - 微信测试号模板消息）
- 数据源: wttr.in (免费天气API)
- 推送: 微信公众平台测试号模板消息 API
- 功能: 早晚问候 + 盐城天气 + 农历生日倒计时 + 智能出行提醒 + 每日中英文语录
- 优势: 消息直接显示在微信聊天列表，无需点进服务号
"""

import json
import urllib.request
import urllib.parse
import urllib.error
import sys
import os
from datetime import datetime
from lunardate import LunarDate

# ============ 配置 ============
CITY = "盐城"
CITY_EN = "Yancheng"  # wttr.in 查询用的英文名

# 农历生日：六月十五
BIRTHDAY_LUNAR_MONTH = 6
BIRTHDAY_LUNAR_DAY = 15

# 问候语
GREETING = "丁总早上好呀！"
DAILY_HABIT = "今天要记得吃早餐和游泳哦~"
FROM_LINE = "--来自丁总的问候"

# 每日心情寄语（轮流使用）
MOOD_MESSAGES = [
    "今天又是元气满满的一天啦！开心一点！",
    "新的一天，新的开始，加油呀！",
    "今天也要元气满满地度过哦！",
    "每一天都值得被认真对待，冲冲冲！",
    "今天也要做个快乐的人呀！",
    "生活明朗，万物可爱，加油！",
    "今天也是充满希望的一天呢！",
    "愿你今天一切顺利，心情美美哒！",
    "新的一天，愿你被世界温柔以待！",
    "今天也要笑着面对一切哦！",
]

# 风向英文 -> 中文映射
WIND_DIR_MAP = {
    "N": "北", "NNE": "北东北", "NE": "东北", "ENE": "东东北",
    "E": "东", "ESE": "东东南", "SE": "东南", "SSE": "南东南",
    "S": "南", "SSW": "南西南", "SW": "西南", "WSW": "西西南",
    "W": "西", "WNW": "西西北", "NW": "西北", "NNW": "北西北",
}

# 天气代码 -> 中文描述映射表 (wttr.in weatherCode)
WEATHER_CODE_MAP = {
    "113": "晴", "116": "多云", "119": "阴", "122": "阴天",
    "143": "薄雾", "176": "局部有雨", "179": "局部有雪",
    "182": "局部雨夹雪", "185": "局部冻毛毛雨",
    "200": "附近有雷阵雨", "227": "吹雪", "230": "暴风雪",
    "248": "雾", "260": "冻雾",
    "263": "局部小毛毛雨", "266": "小毛毛雨",
    "281": "冻毛毛雨", "284": "大冻毛毛雨",
    "293": "局部小雨", "296": "小雨", "299": "间歇中雨",
    "302": "中雨", "305": "间歇大雨", "308": "大雨",
    "311": "小冻雨", "314": "中大冻雨",
    "317": "小雨夹雪", "320": "中大雨夹雪",
    "323": "局部小雪", "326": "小雪", "329": "局部中雪",
    "332": "中雪", "335": "局部大雪", "338": "大雪",
    "350": "冰粒", "353": "附近雷阵雨", "356": "雷阵雨",
    "359": "雷阵雨", "362": "雷阵雪", "365": "雷阵雪",
    "371": "局部暴雪", "374": "中大冰粒", "377": "大冰粒",
    "386": "附近雷阵雨夹雪", "389": "雷阵雨夹雪",
    "392": "附近雷阵雪", "395": "雷阵雪",
}

# 每日中英文正能量语录
DAILY_QUOTES = [
    ("The best time to plant a tree was ten years ago. The second best time is now.", "种一棵树最好的时间是十年前，其次是现在。"),
    ("It is no use doing what you like; you have got to like what you do.", "不能爱哪行才干哪行，要干哪行爱哪行。"),
    ("Believe you can and you're halfway there.", "相信你自己，你已经成功了一半。"),
    ("The only way to do great work is to love what you do.", "做伟大的工作的唯一方法就是热爱你所做的事。"),
    ("Don't watch the clock; do what it does. Keep going.", "不要盯着时钟看，要像时钟一样：不断前行。"),
    ("Success is not final, failure is not fatal: it is the courage to continue that counts.", "成功不是终点，失败也并非末日，最重要的是继续前进的勇气。"),
    ("Your limitation—it's only your imagination.", "你的限制——只是你的想象。"),
    ("Push yourself, because no one else is going to do it for you.", "鞭策自己，因为没人会替你做。"),
    ("Great things never came from comfort zones.", "伟大的成就从不会来自舒适区。"),
    ("Dream it. Wish it. Do it.", "梦想它，期盼它，实现它。"),
    ("Success doesn't just find you. You have to go out and get it.", "成功不会主动找你，你必须主动争取。"),
    ("The harder you work for something, the greater you'll feel when you achieve it.", "为某件事付出越多努力，实现时的成就感就越大。"),
    ("Dream bigger. Do bigger.", "敢于梦想，敢于行动。"),
    ("Don't stop when you're tired. Stop when you're done.", "不要因疲惫而停下，要完成后再停下。"),
    ("Wake up with determination. Go to bed with satisfaction.", "带着决心醒来，带着满足入睡。"),
    ("Do something today that your future self will thank you for.", "今天做一些未来的你会感谢自己的事。"),
    ("Little things make big days.", "小事成就伟大的日子。"),
    ("The secret of getting ahead is getting started.", "领先的秘诀就是开始行动。"),
    ("It's going to be hard, but hard does not mean impossible.", "这会很困难，但困难不等于不可能。"),
    ("Don't wait for opportunity. Create it.", "不要等待机会，创造机会。"),
    ("Sometimes we're tested not to show our weaknesses, but to discover our strengths.", "有时我们被考验，不是为了显露弱点，而是为了发现力量。"),
    ("The key to success is to focus on goals, not obstacles.", "成功的关键是专注于目标，而非障碍。"),
    ("You don't have to be great to start, but you have to start to be great.", "你不必很优秀才能开始，但你必须开始才能变优秀。"),
    ("A year from now you may wish you had started today.", "一年后，你可能会希望今天就开始。"),
    ("Every moment is a fresh beginning.", "每一刻都是全新的开始。"),
    ("Change your thoughts and you change your world.", "改变你的想法，你就改变了你的世界。"),
    ("If you can dream it, you can do it.", "如果你能梦想，你就能做到。"),
    ("Keep your face always toward the sunshine—and shadows will fall behind you.", "永远面向阳光，阴影就会落在你身后。"),
    ("Start where you are. Use what you have. Do what you can.", "始于足下，尽其所有，尽其所能。"),
    ("Happiness depends upon ourselves.", "幸福取决于我们自己。"),
    ("Make each day your masterpiece.", "让每一天都成为你的杰作。"),
    ("Turn your wounds into wisdom.", "把你的伤口变成智慧。"),
    ("What we think, we become.", "我们想什么，就会成为什么。"),
    ("Everything you've ever wanted is on the other side of fear.", "你想要的一切，都在恐惧的另一边。"),
    ("Opportunities don't happen. You create them.", "机会不是等来的，是你创造的。"),
    ("Don't be pushed around by the fears in your mind. Be led by the dreams in your heart.", "不要被内心的恐惧推着走，要被心中的梦想引领。"),
    ("The only limit to our realization of tomorrow will be our doubts of today.", "实现明天理想的唯一障碍是今天的疑虑。"),
    ("Act as if what you do makes a difference. It does.", "行动起来，好像你做的事会带来改变。它确实会。"),
    ("Success usually comes to those who are too busy to be looking for it.", "成功通常降临在那些忙得没时间寻找它的人身上。"),
]


# ============ 天气数据获取 ============

def fetch_weather():
    """从 wttr.in 获取天气数据"""
    url = f"https://wttr.in/{urllib.parse.quote(CITY_EN)}?format=j1&lang=zh"
    req = urllib.request.Request(url, headers={
        "User-Agent": "curl/7.68.0",
        "Accept-Language": "zh-CN,zh;q=0.9"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data
    except Exception as e:
        print(f"[错误] 获取天气数据失败: {e}")
        return None


def get_weather_desc(current):
    """获取中文天气描述"""
    weather_code = str(current.get("weatherCode", ""))
    weather_desc = WEATHER_CODE_MAP.get(weather_code, "")
    if not weather_desc:
        weather_desc = current.get("weatherDesc", [{}])[0].get("value", "未知")
    return weather_desc


def get_wind_direction_cn(eng_dir):
    """将英文风向转换为中文"""
    return WIND_DIR_MAP.get(eng_dir, eng_dir)


# ============ 农历生日 ============

def get_birthday_countdown():
    """计算距离下一个农历生日还有多少天"""
    from datetime import date

    today = date.today()
    current_lunar = LunarDate.from_solar_date(today.year, today.month, today.day)

    try:
        this_year_birthday = LunarDate(
            current_lunar.year, BIRTHDAY_LUNAR_MONTH, BIRTHDAY_LUNAR_DAY
        ).to_solar_date()
    except ValueError:
        this_year_birthday = None

    if this_year_birthday and this_year_birthday >= today:
        next_birthday = this_year_birthday
    else:
        next_birthday = LunarDate(
            current_lunar.year + 1, BIRTHDAY_LUNAR_MONTH, BIRTHDAY_LUNAR_DAY
        ).to_solar_date()

    days_until = (next_birthday - today).days

    if days_until == 0:
        return "今天是丁总的农历生日！生日快乐！"
    return f"距离丁总生日还有{days_until}天"


# ============ 每日语录 ============

def get_daily_quote():
    """根据一年中的第几天，取当日中英文语录"""
    day_of_year = datetime.now().timetuple().tm_yday
    return DAILY_QUOTES[day_of_year % len(DAILY_QUOTES)]


def get_daily_mood():
    """根据一年中的第几天，取当日心情寄语"""
    day_of_year = datetime.now().timetuple().tm_yday
    return MOOD_MESSAGES[day_of_year % len(MOOD_MESSAGES)]


def get_weather_emoji(weather_desc):
    """根据天气描述返回对应的 emoji"""
    if "晴" in weather_desc:
        return "☀️"
    elif "多云" in weather_desc:
        return "⛅"
    elif "阴" in weather_desc:
        return "☁️"
    elif "小雨" in weather_desc or "毛毛雨" in weather_desc:
        return "🌦️"
    elif "中雨" in weather_desc:
        return "🌧️"
    elif "大雨" in weather_desc or "暴雨" in weather_desc:
        return "⛈️"
    elif "雷阵雨" in weather_desc:
        return "⛈️"
    elif "雪" in weather_desc:
        return "❄️"
    elif "雾" in weather_desc:
        return "🌫️"
    else:
        return "🌤️"


def get_uv_description(uv_index):
    """紫外线指数描述"""
    if uv_index <= 2:
        return "低"
    elif uv_index <= 5:
        return "中等"
    elif uv_index <= 7:
        return "高"
    elif uv_index <= 10:
        return "很高"
    else:
        return "极高"


# ============ 智能天气出行提醒 ============

def get_weather_advice(weather_desc, weather_code, max_temp, min_temp, feels_temp):
    """
    根据天气状况、温度生成贴心出行建议。
    返回 (适宜出门的总结语, 具体提醒列表)。
    """
    code = str(weather_code)
    desc = weather_desc
    advices = []
    go_out = ""
    has_precip_advice = False

    if code in ("308", "305") or "暴雨" in desc or "大雨" in desc:
        advices.append("今日有较强降雨，出门务必带好雨伞雨具")
        advices.append("注意避开低洼易积水路段，走路骑车小心湿滑")
        advices.append("能不外出就尽量减少外出，开车请减速慢行")
        go_out = "今日雨势较大，不宜长时间户外活动"
        has_precip_advice = True
    elif code in ("200", "353", "356", "359", "386", "389") or "雷阵雨" in desc:
        advices.append("今日有雷阵雨，出门带伞，注意防雷")
        advices.append("打雷时避免在空旷地带、大树下停留，尽量少用手机")
        go_out = "今日有雷雨，外出请注意安全"
        has_precip_advice = True
    elif code in ("299", "302") or "中雨" in desc:
        advices.append("今日有中雨，出门记得带伞，注意防滑")
        advices.append("路面较湿滑，骑车开车请减速慢行")
        go_out = "今日有雨，出门请带好雨具"
        has_precip_advice = True
    elif code in ("263", "266", "293", "296", "176") or "小雨" in desc or "毛毛雨" in desc:
        advices.append("今日有小雨，出门记得带把伞以备不时之需")
        advices.append("路面略湿滑，注意脚下安全")
        go_out = "今日有小雨，带伞出门更安心"
        has_precip_advice = True
    elif code in ("230", "371", "395") or "暴雪" in desc:
        advices.append("今日有暴雪，建议尽量减少外出")
        advices.append("注意保暖防寒，穿戴好帽子围巾手套")
        advices.append("路面可能结冰湿滑，务必小心慢行")
        go_out = "今日暴雪，不宜外出，注意保暖"
        has_precip_advice = True
    elif code in ("338", "335", "374", "377") or "大雪" in desc:
        advices.append("今日有大雪，出门注意保暖防滑")
        advices.append("路面湿滑，走路开车都要格外小心")
        go_out = "今日大雪，外出请注意安全"
        has_precip_advice = True
    elif code in ("326", "329", "332", "323", "362", "365", "392") or "雪" in desc:
        advices.append("今日有雪，出门注意保暖，小心路面湿滑")
        go_out = "今日有雪，外出注意防寒防滑"
        has_precip_advice = True
    elif code in ("143", "248", "260") or "雾" in desc:
        advices.append("今日有雾，能见度较低，出行注意安全")
        advices.append("开车请减速、开雾灯，保持车距")
        go_out = "今日有雾，出行请注意交通安全"
        has_precip_advice = True

    if max_temp >= 37:
        advices.append(f"今日最高{max_temp}°C，高温炎热，注意防暑降温、多喝水")
        advices.append("尽量避免正午时段长时间户外活动，外出做好防晒")
        if not go_out:
            go_out = "今日天气炎热，不宜长时间外出"
    elif max_temp >= 35:
        advices.append(f"今日最高{max_temp}°C，天气炎热，外出记得防晒补水")
        advices.append("午后紫外线较强，尽量减少暴晒")
        if not go_out:
            go_out = "今日天气较热，外出注意防暑防晒"
    elif max_temp >= 30 and "雨" not in desc and "雪" not in desc and "雷" not in desc:
        advices.append("今日气温偏高，外出注意防晒，多补充水分")
        if not go_out:
            go_out = "今日天气不错，适合外出，注意防晒"
    elif min_temp <= 0:
        advices.append(f"今日最低{min_temp}°C，天气寒冷，出门注意添衣保暖")
        if not has_precip_advice:
            advices.append("注意防冻防滑，骑车开车小心路面结冰")
        if not go_out:
            go_out = "今日天气寒冷，外出请注意保暖"

    if not go_out:
        if code == "113":
            if 18 <= max_temp <= 28:
                advices.append("今日天晴气爽，非常适合外出散步、运动")
                go_out = "今日天气晴好，非常适宜出门"
            else:
                advices.append("今日天气晴朗，适合外出活动")
                go_out = "今日天气晴好，适宜出门"
        elif code in ("116", "119", "122"):
            if 15 <= max_temp <= 28:
                advices.append("今日多云舒适，温度宜人，适合外出走走")
                go_out = "今日天气舒适，适宜出门活动"
            else:
                advices.append("今日云量较多，外出活动注意增减衣物")
                go_out = "今日天气尚可，可以出门"

    if not go_out:
        go_out = "今日天气平稳，可以正常出行"
    if not advices:
        advices.append("天气平稳，正常出行即可，记得带好随身物品")

    return go_out, advices


# ============ 构建模板消息数据 ============

def build_template_data(weather_info):
    """
    构建微信模板消息的 data 字段。
    模板变量: first, date, mood, city, weather, current_temp, temp_range,
    wind, rain, humidity_uv, sun_time, birthday, reminder, quote, remark
    模板里已有标签（如"日期：""天气："），值只放数据本身。
    """
    today_str = datetime.now().strftime("%Y-%m-%d")
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    weekday = weekdays[datetime.now().weekday()]

    birthday_line = get_birthday_countdown()
    english_quote, chinese_quote = get_daily_quote()
    mood_line = get_daily_mood()

    go_out, advices = get_weather_advice(
        weather_info["weather_desc"],
        weather_info["weather_code"],
        weather_info["max_temp"],
        weather_info["min_temp"],
        weather_info["feels_temp"],
    )

    # 温馨提示：出行建议 + 每日习惯提醒
    reminder_parts = [go_out]
    if advices:
        reminder_parts.extend(advices)
    reminder_parts.append(DAILY_HABIT)
    reminder_text = "；".join(reminder_parts)

    data = {
        "first": {
            "value": GREETING,
            "color": "#333333"
        },
        "date": {
            "value": f"{today_str} {weekday}",
            "color": "#1AAD19"
        },
        "mood": {
            "value": mood_line,
            "color": "#888888"
        },
        "city": {
            "value": CITY,
            "color": "#333333"
        },
        "weather": {
            "value": weather_info["weather_desc"],
            "color": "#333333"
        },
        "current_temp": {
            "value": f"{weather_info['current_temp']}°C",
            "color": "#FF6600"
        },
        "temp_range": {
            "value": f"最高温：{weather_info['max_temp']}°C        最低温：{weather_info['min_temp']}°C",
            "color": "#333333"
        },
        "wind": {
            "value": f"风向：{weather_info['wind_dir']}        风力：{weather_info['wind_level']}级",
            "color": "#333333"
        },
        "rain": {
            "value": f"降雨量：{weather_info['precip_mm']}mm        降雨概率：{weather_info['rain_prob']}%",
            "color": "#333333"
        },
        "humidity_uv": {
            "value": f"相对湿度：{weather_info['humidity']}%        紫外线强度指数：{weather_info['uv_index']}",
            "color": "#333333"
        },
        "sun_time": {
            "value": f"日出时间：{weather_info['sunrise']}        日落时间：{weather_info['sunset']}",
            "color": "#333333"
        },
        "birthday": {
            "value": birthday_line,
            "color": "#576B95"
        },
        "reminder": {
            "value": reminder_text,
            "color": "#666666"
        },
        "quote": {
            "value": f"想说：{chinese_quote}",
            "color": "#07C160"
        },
        "remark": {
            "value": f"{english_quote}\n\n{FROM_LINE}",
            "color": "#999999"
        },
    }

    return data


# ============ 生成彩色 HTML 页面 ============

def generate_html_page(weather_info):
    """
    用真实天气数据生成彩色 HTML 页面，保存为 index.html 供 GitHub Pages 部署。
    """
    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    weekday = weekdays[now.weekday()]

    mood_line = get_daily_mood()
    birthday_line = get_birthday_countdown()
    english_quote, chinese_quote = get_daily_quote()
    go_out, advices = get_weather_advice(
        weather_info["weather_desc"],
        weather_info["weather_code"],
        weather_info["max_temp"],
        weather_info["min_temp"],
        weather_info["feels_temp"],
    )
    weather_emoji = get_weather_emoji(weather_info["weather_desc"])
    uv_desc = get_uv_description(weather_info["uv_index"])

    # 生日倒计时拆分
    if "生日快乐" in birthday_line:
        birthday_text = "今天是丁总的农历生日！"
        birthday_sub = "生日快乐，万事如意～"
    else:
        days_num = birthday_line.replace("距离丁总生日还有", "").replace("天", "")
        birthday_text = f"距离丁总生日还有 {days_num} 天"
        birthday_sub = "农历六月十五 · 提前准备惊喜吧～"

    # 出行建议列表
    advice_items = "".join(f"<li>{a}</li>" for a in advices)

    # 降雨量
    precip_str = f"{weather_info['precip_mm']:.1f}mm"

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>每日天气推送 · {today_str}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{
  font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
  background: linear-gradient(160deg, #667eea 0%, #764ba2 40%, #f093fb 100%);
  min-height: 100vh;
  padding: 16px 12px 32px;
  color: #333;
}}
.card {{
  background: rgba(255,255,255,0.95);
  border-radius: 20px;
  padding: 20px 18px;
  margin-bottom: 14px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.12);
  backdrop-filter: blur(10px);
}}

/* 顶部问候 */
.greeting-card {{
  text-align: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  padding: 28px 18px 24px;
}}
.greeting-card .greeting {{
  font-size: 26px;
  font-weight: 700;
  margin-bottom: 8px;
  text-shadow: 0 2px 8px rgba(0,0,0,0.2);
}}
.greeting-card .date {{
  font-size: 15px;
  opacity: 0.85;
  margin-bottom: 6px;
}}
.greeting-card .mood {{
  font-size: 13px;
  opacity: 0.75;
}}

/* 天气主体 */
.weather-main {{
  text-align: center;
  padding: 24px 18px;
}}
.weather-main .city {{
  font-size: 16px;
  color: #888;
  margin-bottom: 4px;
}}
.weather-main .weather-icon {{
  font-size: 52px;
  margin: 8px 0;
}}
.weather-main .temp {{
  font-size: 56px;
  font-weight: 800;
  color: #FF6B35;
  line-height: 1.1;
  text-shadow: 0 2px 8px rgba(255,107,53,0.2);
}}
.weather-main .temp .unit {{
  font-size: 24px;
  color: #FF9558;
}}
.weather-main .weather-desc {{
  font-size: 18px;
  color: #555;
  margin-top: 6px;
  font-weight: 500;
}}
.weather-main .feels {{
  font-size: 13px;
  margin-top: 8px;
  background: #FFF3E0;
  display: inline-block;
  padding: 4px 14px;
  border-radius: 12px;
  color: #FF6B35;
}}

/* 温度范围条 */
.temp-range {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16px;
  padding: 12px 16px;
  background: #f8f9fa;
  border-radius: 14px;
}}
.temp-range .low {{ color: #4A90D9; font-weight: 600; }}
.temp-range .high {{ color: #FF6B35; font-weight: 600; }}
.temp-range .bar {{
  flex: 1;
  height: 8px;
  margin: 0 14px;
  border-radius: 4px;
  background: linear-gradient(90deg, #4A90D9, #FFD93D, #FF6B35);
}}

/* 信息网格 */
.info-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}}
.info-item {{
  background: #f8f9fa;
  border-radius: 14px;
  padding: 14px 12px;
  text-align: center;
}}
.info-item .icon {{ font-size: 24px; margin-bottom: 6px; }}
.info-item .label {{ font-size: 12px; color: #888; margin-bottom: 4px; }}
.info-item .value {{ font-size: 16px; font-weight: 600; color: #333; }}

/* 生日倒计时 */
.birthday-card {{
  background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
  color: #fff;
  text-align: center;
  padding: 22px 18px;
}}
.birthday-card .icon {{ font-size: 32px; margin-bottom: 8px; }}
.birthday-card .text {{
  font-size: 18px;
  font-weight: 700;
  text-shadow: 0 2px 6px rgba(0,0,0,0.15);
}}
.birthday-card .sub {{
  font-size: 12px;
  opacity: 0.8;
  margin-top: 6px;
}}

/* 出行建议 */
.advice-card {{
  border-left: 4px solid #FF6B35;
}}
.advice-card .title {{
  font-size: 15px;
  font-weight: 700;
  color: #FF6B35;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  gap: 6px;
}}
.advice-card .go-out {{
  font-size: 16px;
  font-weight: 600;
  color: #1AAD19;
  margin-bottom: 10px;
  padding: 8px 12px;
  background: #E8F8E8;
  border-radius: 10px;
}}
.advice-card .advice-list {{
  list-style: none;
}}
.advice-card .advice-list li {{
  font-size: 14px;
  color: #555;
  padding: 6px 0;
  padding-left: 18px;
  position: relative;
}}
.advice-card .advice-list li::before {{
  content: "\\25B8";
  position: absolute;
  left: 0;
  color: #FF6B35;
  font-weight: 700;
}}
.advice-card .reminder {{
  margin-top: 12px;
  padding: 10px 14px;
  background: #FFF8E1;
  border-radius: 10px;
  font-size: 14px;
  color: #795548;
}}

/* 每日语录 */
.quote-card {{
  background: linear-gradient(135deg, #2E3192 0%, #1BFFFF 100%);
  color: #fff;
  text-align: center;
  padding: 24px 18px;
}}
.quote-card .icon {{ font-size: 28px; margin-bottom: 10px; }}
.quote-card .cn {{
  font-size: 16px;
  font-weight: 600;
  line-height: 1.6;
  margin-bottom: 10px;
}}
.quote-card .en {{
  font-size: 13px;
  opacity: 0.85;
  line-height: 1.5;
  font-style: italic;
}}

/* 底部 */
.footer {{
  text-align: center;
  padding: 8px;
  font-size: 13px;
  color: rgba(255,255,255,0.7);
}}
</style>
</head>
<body>

<!-- 问候卡 -->
<div class="card greeting-card">
  <div class="greeting">{weather_emoji} {GREETING}</div>
  <div class="date">{today_str} {weekday}</div>
  <div class="mood">{mood_line}</div>
</div>

<!-- 天气主体 -->
<div class="card weather-main">
  <div class="city">{weather_info['weather_desc']} · {CITY}</div>
  <div class="weather-icon">{weather_emoji}</div>
  <div class="temp">{weather_info['current_temp']}<span class="unit">°C</span></div>
  <div class="weather-desc">{weather_info['weather_desc']}</div>
  <div class="feels">体感 {weather_info['feels_temp']}°C</div>
  <div class="temp-range">
    <span class="low">{weather_info['min_temp']}°C</span>
    <div class="bar"></div>
    <span class="high">{weather_info['max_temp']}°C</span>
  </div>
</div>

<!-- 天气详情 -->
<div class="card">
  <div class="info-grid">
    <div class="info-item">
      <div class="icon">🌬️</div>
      <div class="label">风向风力</div>
      <div class="value">{weather_info['wind_dir']} {weather_info['wind_level']}级</div>
    </div>
    <div class="info-item">
      <div class="icon">💧</div>
      <div class="label">降雨概率</div>
      <div class="value">{weather_info['rain_prob']}%</div>
    </div>
    <div class="info-item">
      <div class="icon">🌡️</div>
      <div class="label">相对湿度</div>
      <div class="value">{weather_info['humidity']}%</div>
    </div>
    <div class="info-item">
      <div class="icon">☀️</div>
      <div class="label">紫外线指数</div>
      <div class="value" style="color:#FF6B35">{weather_info['uv_index']} {uv_desc}</div>
    </div>
    <div class="info-item">
      <div class="icon">🌅</div>
      <div class="label">日出时间</div>
      <div class="value">{weather_info['sunrise']}</div>
    </div>
    <div class="info-item">
      <div class="icon">🌇</div>
      <div class="label">日落时间</div>
      <div class="value">{weather_info['sunset']}</div>
    </div>
    <div class="info-item">
      <div class="icon">🌧️</div>
      <div class="label">降雨量</div>
      <div class="value">{precip_str}</div>
    </div>
    <div class="info-item">
      <div class="icon">📊</div>
      <div class="label">体感温度</div>
      <div class="value">{weather_info['feels_temp']}°C</div>
    </div>
  </div>
</div>

<!-- 生日倒计时 -->
<div class="card birthday-card">
  <div class="icon">🎂</div>
  <div class="text">{birthday_text}</div>
  <div class="sub">{birthday_sub}</div>
</div>

<!-- 出行建议 -->
<div class="card advice-card">
  <div class="title">🚶 出行建议</div>
  <div class="go-out">✅ {go_out}</div>
  <ul class="advice-list">
    {advice_items}
  </ul>
  <div class="reminder">🏊 {DAILY_HABIT}</div>
</div>

<!-- 每日语录 -->
<div class="card quote-card">
  <div class="icon">💌</div>
  <div class="cn">{chinese_quote}</div>
  <div class="en">{english_quote}</div>
</div>

<!-- 底部 -->
<div class="footer">{FROM_LINE}</div>

</body>
</html>"""

    return html


# ============ 微信 API ============

def get_access_token(appid, appsecret):
    """获取微信 access_token"""
    url = (
        f"https://api.weixin.qq.com/cgi-bin/token"
        f"?grant_type=client_credential&appid={appid}&secret={appsecret}"
    )
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        if "access_token" in result:
            return result["access_token"]
        else:
            print(f"[错误] 获取 access_token 失败: {result}")
            return None
    except Exception as e:
        print(f"[错误] 获取 access_token 异常: {e}")
        return None


def send_template_message(access_token, openid, template_id, data, url=""):
    """发送微信模板消息"""
    url_to_use = url if url else "https://tianqi.moji.com/weather/china/jiangsu/yancheng"
    api_url = f"https://api.weixin.qq.com/cgi-bin/message/template/send?access_token={access_token}"
    payload = {
        "touser": openid,
        "template_id": template_id,
        "url": url_to_use,
        "data": data
    }
    try:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(api_url, data=body, headers={
            "Content-Type": "application/json"
        })
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        if result.get("errcode") == 0:
            print(f"[成功] 模板消息发送成功！msgid: {result.get('msgid', '')}")
            return True
        else:
            print(f"[失败] 模板消息发送失败: {result}")
            return False
    except Exception as e:
        print(f"[错误] 发送模板消息异常: {e}")
        return False


# ============ 配置读取 ============

def load_wx_config():
    """
    获取微信配置: 环境变量 > 配置文件
    需要: appid, appsecret, openid, template_id
    """
    appid = os.environ.get("WX_APPID", "")
    appsecret = os.environ.get("WX_APPSECRET", "")
    openid = os.environ.get("WX_OPENID", "")
    template_id = os.environ.get("WX_TEMPLATE_ID", "")

    if not appid:
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config_wx.json")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                appid = config.get("appid", "")
                appsecret = config.get("appsecret", "")
                openid = config.get("openid", "")
                template_id = config.get("template_id", "")
            except Exception:
                pass

    return appid, appsecret, openid, template_id


# ============ 主流程 ============

def main():
    appid, appsecret, openid, template_id = load_wx_config()

    missing = []
    if not appid:
        missing.append("WX_APPID")
    if not appsecret:
        missing.append("WX_APPSECRET")
    if not openid:
        missing.append("WX_OPENID")
    if not template_id:
        missing.append("WX_TEMPLATE_ID")

    if missing:
        print("[错误] 缺少微信配置: " + ", ".join(missing))
        print("请通过环境变量或 config_wx.json 提供:")
        print('  {"appid": "xxx", "appsecret": "xxx", "openid": "xxx", "template_id": "xxx"}')
        sys.exit(1)

    print(f"[{datetime.now().strftime('%H:%M:%S')}] 开始获取 {CITY} 天气数据...")

    data = fetch_weather()
    if not data:
        sys.exit(1)

    current = data.get("current_condition", [{}])[0]
    today = data.get("weather", [{}])[0]
    hourly = today.get("hourly", [{}])[0]
    astronomy = today.get("astronomy", [{}])[0]

    # 当前温度
    current_temp = int(current.get("temp_C", 0))
    # 体感温度
    feels_temp = int(current.get("FeelsLikeC", current_temp))
    # 风向/风力
    wind_dir_eng = current.get("winddir16Point", "")
    wind_dir = get_wind_direction_cn(wind_dir_eng)
    wind_speed = int(current.get("windspeedKmph", 0))
    # 风力等级：根据风速 km/h 估算
    if wind_speed < 1:
        wind_level = 0
    elif wind_speed <= 5:
        wind_level = 1
    elif wind_speed <= 11:
        wind_level = 2
    elif wind_speed <= 19:
        wind_level = 3
    elif wind_speed <= 28:
        wind_level = 4
    elif wind_speed <= 38:
        wind_level = 5
    elif wind_speed <= 49:
        wind_level = 6
    elif wind_speed <= 61:
        wind_level = 7
    elif wind_speed <= 74:
        wind_level = 8
    elif wind_speed <= 88:
        wind_level = 9
    elif wind_speed <= 102:
        wind_level = 10
    elif wind_speed <= 117:
        wind_level = 11
    else:
        wind_level = 12
    # 湿度
    humidity = int(current.get("humidity", 0))
    # 紫外线
    uv_index = int(current.get("uvIndex", 0))
    # 降雨量 / 降雨概率
    precip_mm = float(current.get("precipMM", 0))
    rain_prob = int(hourly.get("chanceofrain", 0))
    # 日出日落
    sunrise = astronomy.get("sunrise", "--:--")
    sunset = astronomy.get("sunset", "--:--")

    weather_info = {
        "weather_desc": get_weather_desc(current),
        "weather_code": str(current.get("weatherCode", "")),
        "current_temp": current_temp,
        "max_temp": int(today.get("maxtempC", 0)),
        "min_temp": int(today.get("mintempC", 0)),
        "feels_temp": feels_temp,
        "wind_dir": wind_dir,
        "wind_level": wind_level,
        "humidity": humidity,
        "uv_index": uv_index,
        "precip_mm": precip_mm,
        "rain_prob": rain_prob,
        "sunrise": sunrise,
        "sunset": sunset,
    }

    print(f"[完成] 天气: {weather_info['weather_desc']}, "
          f"当前: {weather_info['current_temp']}°C, "
          f"最高: {weather_info['max_temp']}°C, "
          f"最低: {weather_info['min_temp']}°C, "
          f"风向: {weather_info['wind_dir']}, "
          f"湿度: {weather_info['humidity']}%, "
          f"UV: {weather_info['uv_index']}")

    template_data = build_template_data(weather_info)

    # 生成彩色 HTML 页面并保存到 public/index.html（供 GitHub Pages 部署）
    html_content = generate_html_page(weather_info)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    public_dir = os.path.join(script_dir, "public")
    os.makedirs(public_dir, exist_ok=True)
    html_path = os.path.join(public_dir, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[完成] HTML 页面已生成: {html_path}")

    # GitHub Pages URL（从环境变量读取，本地测试时可不设）
    github_pages_url = os.environ.get("GITHUB_PAGES_URL", "")
    if github_pages_url:
        print(f"[信息] 模板消息详情链接: {github_pages_url}")

    print("[推送] 正在获取 access_token...")
    access_token = get_access_token(appid, appsecret)
    if not access_token:
        print("[失败] 无法获取 access_token，请检查 appid 和 appsecret")
        sys.exit(1)

    print("[推送] 正在发送模板消息到微信...")
    success = send_template_message(access_token, openid, template_id, template_data, url=github_pages_url)

    if success:
        print("[完成] 今日天气推送成功！")
    else:
        print("[失败] 推送失败，请检查 openid 和 template_id 是否正确")
        sys.exit(1)


if __name__ == "__main__":
    main()

# 每日天气微信推送（丁总定制版）

每天自动推送彩色天气页面到微信，消息直接显示在聊天列表，点击"详情"查看五颜六色的天气卡片。

## 推送效果

微信聊天列表收到模板消息 → 点击"详情" → 打开彩色 HTML 天气页面，包含：

- 紫色渐变问候卡（丁总早上好 + 日期 + 心情寄语）
- 橙色大温度 + 天气图标 + 体感温度 + 温度范围条
- 天气详情网格（风向风力、降雨概率、湿度、紫外线、日出日落、降雨量、体感温度）
- 红色生日倒计时卡（农历六月十五）
- 出行建议（根据天气智能生成，暴雨/高温/雪天等不同提醒）
- 蓝绿渐变每日语录卡（中英文正能量语录，每天不同）

## 云端部署步骤（GitHub Actions，无需开电脑）

### 前置准备

1. 注册微信测试号：https://mp.weixin.qq.com/debug/cgi-bin/sandbox?t=sandbox/login
2. 用接收推送的微信扫码登录测试号
3. 记下 **appID** 和 **appsecret**
4. 在测试号页面"测试号二维码"扫码关注，记下你的 **openid**
5. 在"模板消息接口"新增模板，记下 **模板ID**

模板内容参考（每行一个变量，标签写在模板里）：

```
{{first.DATA}}
日期：{{date.DATA}}
{{mood.DATA}}
地区：{{city.DATA}}
天气：{{weather.DATA}}
当前温度：{{current_temp.DATA}}
{{temp_range.DATA}}
{{wind.DATA}}
{{rain.DATA}}
{{humidity_uv.DATA}}
{{sun_time.DATA}}
{{birthday.DATA}}
{{reminder.DATA}}
{{quote.DATA}}
{{remark.DATA}}
```

### 第一步：创建 GitHub 仓库并上传代码

1. 登录 GitHub，访问 https://github.com/new
2. Repository name 填：`weather-push`（名字随意）
3. 选 Public（GitHub Pages 免费版需要 Public 仓库）
4. 点 Create repository
5. 上传以下文件到仓库：
   - `weather_push_wx.py`
   - `.github/workflows/weather-push.yml`
   - `.gitignore`

### 第二步：配置 GitHub Secrets

1. 仓库页面点 Settings → Secrets and variables → Actions
2. 依次添加以下 Secrets：

| Name | 值 |
|------|-----|
| `WX_APPID` | 微信测试号 appID |
| `WX_APPSECRET` | 微信测试号 appsecret |
| `WX_OPENID` | 你的 openid |
| `WX_TEMPLATE_ID` | 模板ID |

### 第三步：开启 GitHub Pages

1. 仓库页面点 Settings → Pages
2. Source 选择 **GitHub Actions**
3. 保存

### 第四步：测试运行

1. 仓库页面点 Actions 标签
2. 左侧选 每日天气推送
3. 点 Run workflow → Run workflow
4. 等几十秒，微信收到消息就成功了
5. 点消息中的"详情"即可看到彩色天气页面

之后每天北京时间 9:30 自动推送，无需开电脑。

## 工作原理

```
GitHub Actions 定时触发 (每天 9:30)
  ↓
Python 脚本获取盐城天气数据 (wttr.in API)
  ↓
生成彩色 index.html 页面
  ↓
发送微信模板消息 (含 GitHub Pages 链接)
  ↓
部署 index.html 到 GitHub Pages
  ↓
微信收到消息 → 点击"详情" → 打开彩色页面
```

## 修改配置

编辑 `weather_push_wx.py` 顶部配置区：

```python
CITY = "盐城"              # 城市名
CITY_EN = "Yancheng"       # wttr.in 查询用英文名
BIRTHDAY_LUNAR_MONTH = 6   # 农历生日月份
BIRTHDAY_LUNAR_DAY = 15    # 农历生日日期
GREETING = "丁总早上好呀！"  # 问候语
DAILY_HABIT = "今天要记得吃早餐和游泳哦~"  # 每日提醒
```

修改推送时间：编辑 `.github/workflows/weather-push.yml` 中的 cron 表达式
- 格式：分 时 日 月 周（UTC 时间）
- 北京时间 = UTC + 8
- 例：早上 9:30 北京时间 = UTC 1:30 → `30 1 * * *`

## 依赖

- 天气数据：[wttr.in](https://wttr.in)（免费，无需 API key）
- 农历计算：[lunardate](https://pypi.org/project/lunardate/)
- 微信推送：微信公众平台测试号模板消息
- 页面部署：GitHub Pages
- 定时执行：GitHub Actions

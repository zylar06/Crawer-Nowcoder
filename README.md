# Crawer-Nowcoder（牛客网招聘信息爬虫）

基于 Playwright(WebKit) 的牛客网招聘信息采集脚本，支持抓取公司 Logo（图片 URL）等字段，并导出为 JSON。

## 功能
- 抓取校招推荐页职位列表：职位名称、公司、薪资、地点、公司 Logo、详情链接
- 支持分页/滚动加载（按页数上限控制）
- 支持 GUI 模式便于调试
- Cookie 登录（不在仓库中保存任何 Cookie）

## 免责声明
- 本项目仅用于学习与研究，请遵守网站的服务条款与相关法律法规。
- 请勿进行高频抓取、绕过风控或用于任何商业用途。
- 由使用者行为产生的任何后果由使用者自行承担。

## 环境要求
- Python 3.10+
- Playwright

推荐使用 `uv` 管理依赖（也可用 pip）。

## 安装

### 使用 uv（推荐）
```bash
uv sync
uv run playwright install webkit
```

### 使用 pip
```bash
pip install -e .
playwright install webkit
```

## 使用方法

### 1）获取 Cookie（手动登录一次）
```bash
uv run nowcoder-cookie
```

登录成功后会在本机生成 `cookies/nowcoder_cookies.json`（已在 .gitignore 中忽略）。

### 2）运行爬虫
```bash
uv run nowcoder-crawl --pages 2 --output nowcoder_jobs.json
```

开启 GUI 便于观察：
```bash
uv run nowcoder-crawl --gui --pages 2
```

## 输出字段说明
输出为 JSON，结构如下：
- `status`: `success` / `failed`
- `total`: 条目数
- `items`: 列表
  - `title`: 职位名称
  - `company_name`: 公司名称
  - `salary`: 薪资
  - `location`: 地点（通常是卡片标签中的城市）
  - `company_logo`: 公司 Logo 图片 URL（可能为 URL 或 data:）
  - `detail_url`: 详情页链接
  - `index`: 当前页内序号

## 常见问题

### Q: 为什么 `company_logo` 有时是 `data:image/...`？
某些图片可能以内联 data URL 的形式出现，这是页面渲染策略导致的。你可以在后处理时过滤 `company_logo` 以 `data:` 开头的条目，或在详情页二次解析获取真实 URL。

### Q: 为什么页数不生效？
牛客页面可能是滚动加载，并不一定存在明确“下一页”按钮。本项目会优先尝试点击下一页，否则退化为滚动加载并判断是否出现新卡片。

## 开源贡献
欢迎 PR / Issue。提交前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证
MIT License，详见 [LICENSE](LICENSE)。


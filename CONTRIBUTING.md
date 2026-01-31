# 贡献指南

感谢你愿意贡献本项目！

## 提交 Issue
- 请先搜索是否已有类似问题
- 提供可复现步骤、运行命令、关键日志（注意打码 Cookie/隐私信息）
- 如果是页面结构变更导致解析失败，请尽量附上对应页面的 DOM 片段（同样注意隐私）

## 提交 Pull Request
- 保持改动聚焦：一个 PR 解决一件事
- 避免提交敏感文件：Cookie、抓取结果 JSON、`.env` 等（仓库已通过 `.gitignore` 忽略）
- 保持代码风格一致，并确保脚本可运行

## 开发环境
推荐使用 `uv`：
```bash
uv sync
uv run playwright install webkit
```

## 本地测试
```bash
uv run nowcoder-cookie
uv run nowcoder-crawl --gui --pages 1
```


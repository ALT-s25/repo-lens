# RepoLens

用 Python AST 分析本地 Python 项目的模块依赖，生成可在 GitHub Markdown 中展示的 Mermaid 图。

## 使用

`python main.py ../project` 输出 Markdown。可用 `--output graph.md` 保存到新文件。传入导入根目录，例如 src。支持静态 import 和相对导入，不分析运行时动态导入，条件分支也会计入。

## 测试

使用 Python 3.10+，无需第三方依赖。运行 `python -m unittest`。

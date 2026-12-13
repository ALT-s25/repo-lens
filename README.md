# RepoLens

用 Python AST 分析本地 Python 项目的模块依赖，生成可在 GitHub Markdown 中展示的 Mermaid 图。

## 打开桌面版

安装含 Tkinter 的 Python 3.10 或更新版本。点击仓库右上方 **Code → Download ZIP**，解压后双击 **start.cmd**。也可以在项目目录运行 `python gui.py`。

## 第一次使用

先分析默认目录。找到 test_main 指向 main 的箭头，表示测试文件导入了主模块。另存为 graph.md，在 GitHub 打开文件即可看到图形。



示例输出（实际内容取决于本机）

```text
graph LR
  a["main"] --> b["utils"]
```

没有箭头时，检查模块是否互相导入。若代码位于 src 下，直接选择 src。动态导入不会出现在静态结果中。试着画出 a.py 导入 b.py 的最小例子。

## 代码如何工作

modules 建立模块名到路径的索引。ast.parse 将源码变成语法树，ast.walk 找到 import 和 from 语句。导入目标与本地模块名取交集后生成 Mermaid 边。

## 使用

`python main.py ../project` 输出 Markdown。可用 `--output graph.md` 保存到新文件。传入导入根目录，例如 src。支持静态 import 和相对导入，不分析运行时动态导入，条件分支也会计入。

## 测试

使用 Python 3.10+，无需第三方依赖。运行 `python -m unittest`。

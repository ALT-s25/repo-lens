# RepoLens 源码实验课

## 先做一次预测

新建 a.py 写 import b，再建空 b.py。分析所在目录，预期只有 a 指向 b 的一条边。给 b.py 加上 import a，观察环。

## 沿着代码找答案

打开 **main.py → modules → imports → report**，先找到处理输入的函数，再观察返回值。

ast.parse 把文本变成一棵树。遍历 Import 节点得到模块名，和文件索引取交集能过滤掉外部包。每个模块只分析一次，因此双向引用不会让程序无限递归。

## 动手验证

实现循环检测。用集合记录当前递归路径，当下一节点已经在该路径上时报告环。不要把所有曾访问过的节点都判为环。用 a→b、a→c、c→b 验证。

## 检查改动

在项目根目录运行 `python -m unittest`。写下预期结果、实际结果和能解释差异的那一行代码。

## 从源码自行打包

在 Windows 项目目录运行以下命令。

```powershell
python -m pip install pyinstaller==6.22.3
python -m PyInstaller --onefile --name RepoLens --windowed gui.py
```

发布文件的 SHA-256 为 `c174d48ee429d14d87d5e49adb762790a28bd0e37db5b467e82e52deedac373d`。本地重建的二进制哈希可能不同。

## AI 请求实验

在 assistant_local.py 中看 enrich。system 定义任务，prompt 放预览内容，stream 关闭分段响应。test_ai.py 用模拟连接返回固定 JSON，只检查客户端逻辑。关闭 Ollama 后尝试解读，预览应保留。换成可用的本地模型后，核对输出是否虚构文件或命令。

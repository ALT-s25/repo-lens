import argparse
import ast
import os
import tokenize
from pathlib import Path


def modules(root):
    found = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in sorted(dirs) if not d.startswith(".") and d not in {"venv","build","dist","node_modules"}]
        for file in sorted(files):
            path = Path(folder)/file
            if path.suffix != ".py" or path.is_symlink():
                continue
            parts = list(path.relative_to(root).with_suffix("").parts)
            if parts[-1] == "__init__":
                parts.pop()
            if parts and all(p.isidentifier() for p in parts):
                found[".".join(parts)] = path
    return found


def imports(tree, package):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = package[:len(package)-node.level+1] if node.level else []
            prefix = ".".join(base + ([node.module] if node.module else []))
            yield prefix
            for alias in node.names:
                yield ".".join(filter(None, [prefix, alias.name]))


def report(root):
    files = modules(root)
    ids = {name:f"m{i}" for i,name in enumerate(files)}
    lines = ["# Python 模块依赖", "", "箭头从导入方指向依赖项。", "", "```mermaid", "graph LR"]
    errors = []
    for name,path in files.items():
        lines.append(f'  {ids[name]}["{name}"]')
        try:
            with tokenize.open(path) as stream:
                tree = ast.parse(stream.read())
        except (SyntaxError, UnicodeError, OSError):
            errors.append(name)
            continue
        package = name.split(".")
        if path.stem != "__init__":
            package.pop()
        for target in sorted(set(imports(tree, package)) & files.keys() - {name}):
            lines.append(f"  {ids[name]} --> {ids[target]}")
    if not files:
        return "未发现可分析的 Python 模块。"
    lines += ["```", "", f"模块数 {len(files)}"]
    if errors:
        lines.append("解析失败 " + ", ".join(errors))
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.folder.is_dir():
        parser.error("目录不存在")
    result = report(args.folder)
    if args.output:
        with args.output.open("x", encoding="utf8") as out:
            out.write(result)
    else:
        print(result)

import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from threading import Thread
from queue import Queue
import subprocess
import sys
import os

NAME = 'RepoLens'
TITLE = '查看 Python 模块依赖'
HELP = '选择能直接看到 Python 模块的文件夹。将生成的 Markdown 放到 GitHub 里查看依赖图。'
ACTION = '分析依赖'
COLOR = '#674497'
ROOT = Path(__file__).resolve().parent
queue = Queue()


def run(args):
    try:
        result = subprocess.run(
            [sys.executable, str(ROOT / "main.py"), *args],
            capture_output=True, encoding="utf-8", errors="replace", timeout=90,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        queue.put((result.returncode, result.stderr if result.returncode else result.stdout))
    except (OSError, subprocess.TimeoutExpired) as exc:
        queue.put((1, str(exc)))


def poll():
    if queue.empty():
        window.after(120, poll)
        return
    code, output = queue.get()
    display.delete("1.0", "end")
    display.insert("end", output)
    status.set("执行失败，请检查输入和权限" if code else "已完成，可复制或另存结果")
    start.config(state="normal")


def execute():
    args = []
    if NAME in ("ReadmeCraft", "RepoLens"):
        if not field.get().strip() or not Path(field.get()).is_dir():
            return messagebox.showwarning(NAME, "请选择已有的项目目录")
        args.append(str(Path(field.get()).resolve()))
        if NAME == "ReadmeCraft":
            if not summary.get().strip():
                return messagebox.showwarning(NAME, "请填写项目用途")
            args.append("--summary=" + summary.get().strip())
    elif NAME == "PortPilot" and field.get().strip():
        port = field.get().strip()
        if not port.isascii() or not port.isdecimal() or len(port)>5 or not 1 <= int(port) <= 65535:
            return messagebox.showwarning(NAME, "请输入 1 到 65535 的端口号，或留空")
        args.append(port)
    start.config(state="disabled")
    status.set("处理中…")
    Thread(target=run, args=(args,), daemon=True).start()
    window.after(120, poll)


def choose():
    path = filedialog.askdirectory()
    if path:
        field.set(path)


def save():
    ext = ".md" if NAME in ("ReadmeCraft", "RepoLens") else ".txt"
    path = filedialog.asksaveasfilename(defaultextension=ext, initialfile=NAME + ext)
    if path:
        try:
            with open(path, "x", encoding="utf-8") as f:
                f.write(display.get("1.0", "end-1c"))
            status.set("已保存到 " + path)
        except OSError as exc:
            messagebox.showerror(NAME, "请换一个新文件名。"+str(exc))


def copy():
    window.clipboard_clear()
    window.clipboard_append(display.get("1.0", "end-1c"))
    status.set("已复制")


window = tk.Tk()
window.title(NAME)
window.geometry("900x700")
window.minsize(640, 540)
window.configure(bg="#f2f5f9")
window.option_add("*Font", "{Microsoft YaHei UI} 11")
tk.Label(window, text=NAME, font=("Segoe UI", 17, "bold"), bg=COLOR, fg="white",
         anchor="w", padx=30, pady=14).pack(fill="x")
panel = tk.Frame(window, bg="#f2f5f9")
panel.pack(fill="both", expand=True, padx=30, pady=18)
tk.Label(panel, text=TITLE, bg=panel["bg"], fg="#162638", font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w")
tk.Label(panel, text=HELP, bg=panel["bg"], fg="#41556c", wraplength=565, justify="left").pack(anchor="w", pady=8)


def button(parent, text, command, bg="white", fg="#203550"):
    widget = tk.Button(parent, text=text, command=command, bg=bg, fg=fg, relief="flat",
                       cursor="hand2", padx=16, pady=7)
    widget.pack(side="left", padx=(0, 10))
    return widget


def line():
    row = tk.Frame(panel, bg=panel["bg"])
    row.pack(fill="x", pady=6)
    return row


def entry(label, value):
    row = line()
    tk.Label(row, text=label, bg=panel["bg"]).pack(side="left")
    var = tk.StringVar(value=value)
    tk.Entry(row, textvariable=var, relief="flat").pack(side="left", fill="x", expand=True, ipady=7, padx=8)
    return row, var


if NAME in ("ReadmeCraft", "RepoLens"):
    row, field = entry("项目目录", str(ROOT))
    button(row, "浏览…", choose)
    if NAME == "ReadmeCraft":
        _, summary = entry("项目用途", "一个帮助开发者整理项目说明的工具")
elif NAME == "PortPilot":
    _, field = entry("端口号", "8765")
toolbar = line()
start = button(toolbar, ACTION, execute, COLOR, "white")
button(toolbar, "复制", copy)
button(toolbar, "另存为…", save)
status = tk.StringVar(value="就绪")
tk.Label(panel, textvariable=status, bg=panel["bg"], fg=COLOR).pack(anchor="w", pady=6)
display = ScrolledText(panel, bg="white", fg="#172d48", relief="flat", padx=16, pady=15,
                       font=("Consolas", 12), wrap="word")
display.pack(fill="both", expand=True)
display.insert("end", "示例输出（尚未运行）\n\n" + 'graph LR\n  a["main"] --> b["utils"]')
window.mainloop()

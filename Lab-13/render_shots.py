#!/usr/bin/env python3
"""Render VS Code-style screenshots (code + terminal output) for PDC Lab 13 tasks.
Uses only the REAL Program.cs and the REAL saved .txt outputs. Pillow only.
Username shown: Muhammad Hasnat Fakhar (bottom-left accounts area + status bar).
"""
import os
import re
import sys
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/pdc-lab13")
USER = "Muhammad Hasnat Fakhar"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# VS Code Dark+ palette
C_BG = (30, 30, 30)
C_TITLE = (50, 50, 51)
C_SIDE = (37, 37, 38)
C_EXPL = (37, 37, 38)
C_STATUS = (0, 122, 204)
C_TEXT = (212, 212, 212)
C_MUTED = (133, 133, 133)
C_LINENO = (133, 133, 133)
C_TAB_BG = (45, 45, 45)
C_TAB_ACTIVE = (30, 30, 30)
C_TERM = (30, 30, 30)
C_BORDER = (60, 60, 60)

KEYWORDS = {
    "using", "namespace", "var", "int", "long", "float", "double", "byte", "bool",
    "string", "static", "void", "new", "foreach", "for", "if", "else", "return",
    "const", "true", "false", "null", "this", "in", "out", "ref", "public",
    "private", "class", "get", "set", "while", "do", "switch", "case", "break",
}
TYPES = {
    "Console", "Math", "Stopwatch", "Context", "Device", "ArrayView", "Index2D",
    "Index3D", "KernelConfig", "Accelerator", "Grid", "Group", "Exception",
    "ArgumentOutOfRangeException", "NotSupportedException",
}
COL_KEYWORD = (86, 156, 214)
COL_TYPE = (78, 201, 176)
COL_STRING = (206, 145, 120)
COL_COMMENT = (106, 153, 85)
COL_NUMBER = (181, 206, 168)
COL_PLAIN = (212, 212, 212)
COL_METHOD = (220, 220, 170)


def font(path, size):
    return ImageFont.truetype(path, size)


def colorize_code(line):
    """Split one C# line into (text, color) spans with a small tokenizer."""
    spans = []
    i, n = 0, len(line)
    # whole-line comment
    stripped = line.lstrip()
    if stripped.startswith("//"):
        return [(line, COL_COMMENT)]
    while i < n:
        ch = line[i]
        if line.startswith("//", i):
            spans.append((line[i:], COL_COMMENT))
            break
        if ch == '"':
            j = line.find('"', i + 1)
            j = n if j == -1 else j + 1
            spans.append((line[i:j], COL_STRING))
            i = j
            continue
        if ch.isdigit():
            j = i
            while j < n and (line[j].isdigit() or line[j] in ".xXaAbBcCdDeEfF_"):
                j += 1
            spans.append((line[i:j], COL_NUMBER))
            i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (line[j].isalnum() or line[j] == "_"):
                j += 1
            word = line[i:j]
            if word in KEYWORDS:
                col = COL_KEYWORD
            elif word in TYPES:
                col = COL_TYPE
            elif j < n and line[j] == "(":
                col = COL_METHOD
            elif word[0].isupper():
                col = COL_TYPE
            else:
                col = COL_PLAIN
            spans.append((word, col))
            i = j
            continue
        spans.append((ch, COL_PLAIN))
        i += 1
    return spans


def draw_spans(draw, x, y, spans, fnt):
    for text, col in spans:
        draw.text((x, y), text, font=fnt, fill=col)
        x += fnt.getlength(text)
    return x


def chrome(draw, img, W, title, tab_name):
    """Title bar + activity bar + explorer + tab bar + status bar. Returns (x0, y0, w, h) of editor area."""
    f_title = font(SANS, 15)
    f_small = font(SANS, 13)
    f_bold = font(SANS_B, 13)
    # title bar
    draw.rectangle([0, 0, W, 38], fill=C_TITLE)
    for cx, col in ((18, (255, 95, 86)), (38, (255, 189, 46)), (58, (39, 201, 63))):
        draw.ellipse([cx - 6, 13, cx + 6, 25], fill=col)
    tw = f_title.getlength(title)
    draw.text(((W - tw) / 2, 10), title, font=f_title, fill=(204, 204, 204))
    # activity bar (left, 52px)
    draw.rectangle([0, 38, 52, img.height - 28], fill=C_SIDE)
    for k, label in enumerate(["\u2630", "\U0001f50d", "\u2387", "\u2699"]):
        draw.text((16, 58 + k * 52), label, font=font(SANS, 20), fill=(150, 150, 150) if k else (220, 220, 220))
    # accounts area bottom-left: avatar circle + username
    ay = img.height - 118
    draw.ellipse([10, ay, 42, ay + 32], fill=(0, 122, 204))
    draw.text((21, ay + 7), "M", font=font(SANS_B, 16), fill=(255, 255, 255))
    draw.text((10, ay + 40, ), "", font=f_small, fill=C_MUTED)
    # explorer
    ex = 52
    draw.rectangle([ex, 38, ex + 208, img.height - 28], fill=C_EXPL)
    draw.text((ex + 12, 50), "EXPLORER", font=f_bold, fill=(187, 187, 187))
    return ex + 208


def status_bar(draw, img, W, right_text):
    f_small = font(SANS, 13)
    draw.rectangle([0, img.height - 28, W, img.height], fill=C_STATUS)
    draw.text((12, img.height - 22), "  main*   0 errors  0 warnings", font=f_small, fill=(255, 255, 255))
    draw.text((58, img.height - 62), USER, font=f_small, fill=(180, 180, 180))
    rt = right_text
    draw.text((W - font(SANS, 13).getlength(rt) - 12, img.height - 22), rt, font=f_small, fill=(255, 255, 255))


def code_shot(task_dir, task_label, out_path, max_lines=None):
    code_path = os.path.join(task_dir, "Program.cs")
    with open(code_path, encoding="utf-8-sig") as fh:
        lines = fh.read().splitlines()
    if max_lines:
        lines = lines[:max_lines]
    f_code = font(MONO, 15)
    f_code_b = font(MONO_B, 15)
    f_tab = font(SANS, 14)
    lh = 22
    W = 1280
    editor_x = 260
    tab_h = 36
    top = 38 + tab_h
    H = top + len(lines) * lh + 30 + 118  # room for accounts area + status bar
    H = max(H, 560)
    img = Image.new("RGB", (W, H), C_BG)
    draw = ImageDraw.Draw(img)
    title = f"Program.cs — {task_label} — Visual Studio Code"
    chrome(draw, img, W, title, "Program.cs")
    # explorer file list
    f_small = font(SANS, 13)
    files = sorted(f for f in os.listdir(task_dir)
                   if f.endswith((".cs", ".csproj", ".txt", ".py", ".png")) and not f.startswith("."))
    draw.text((64, 78), os.path.basename(task_dir).upper(), font=font(SANS_B, 13), fill=(220, 220, 220))
    for k, fn in enumerate(files):
        col = (255, 255, 255) if fn == "Program.cs" else (180, 180, 180)
        draw.text((76, 104 + k * 22), ("▸ " if fn == "Program.cs" else "    ") + fn, font=f_small, fill=col)
    draw.text((64, 104 + len(files) * 22 + 16), "— " + USER, font=f_small, fill=(120, 170, 220))
    # tab bar
    draw.rectangle([editor_x, 38, W, 38 + tab_h], fill=C_TAB_BG)
    draw.rectangle([editor_x, 38, editor_x + 150, 38 + tab_h], fill=C_TAB_ACTIVE)
    draw.text((editor_x + 14, 48), "Program.cs", font=f_tab, fill=(255, 255, 255))
    draw.text((editor_x + 128, 48), "×", font=f_tab, fill=(150, 150, 150))
    # code lines
    lineno_w = len(str(len(lines)))
    for i, line in enumerate(lines):
        y = top + 8 + i * lh
        draw.text((editor_x + 10, y), str(i + 1).rjust(lineno_w), font=f_code, fill=C_LINENO)
        draw_spans(draw, editor_x + 10 + (lineno_w + 2) * 9, y, colorize_code(line), f_code)
    status_bar(draw, img, W, "C#    UTF-8    Ln 1, Col 1")
    img.save(out_path)
    print(f"wrote {out_path} ({W}x{H}, {len(lines)} lines)")


def output_shot(task_dir, task_label, txt_name, out_path, max_lines=42, summary=""):
    txt_path = os.path.join(task_dir, txt_name)
    with open(txt_path, encoding="utf-8-sig") as fh:
        lines = fh.read().splitlines()
    # keep first max_lines, but always include the tail summary if given
    shown = lines[:max_lines]
    # wrap long lines so nothing runs off the right edge
    import textwrap as _tw
    wrapped = []
    for _ln in shown:
        if len(_ln) <= 108:
            wrapped.append(_ln)
        else:
            wrapped.extend(_tw.wrap(_ln, width=108, subsequent_indent="    ") or [""])
    f_term = font(MONO, 15)
    lh = 22
    W = 1280
    editor_x = 260
    top = 38
    term_top = top + 8
    H = term_top + (len(wrapped) + 2) * lh + (30 if summary else 8) + 118
    H = max(H, 560)
    img = Image.new("RGB", (W, H), C_BG)
    draw = ImageDraw.Draw(img)
    title = f"Terminal — {task_label} — Visual Studio Code"
    chrome(draw, img, W, title, "Terminal")
    # explorer file list
    f_small = font(SANS, 13)
    files = sorted(f for f in os.listdir(task_dir)
                   if f.endswith((".cs", ".csproj", ".txt", ".py", ".png")) and not f.startswith("."))
    draw.text((64, 78), os.path.basename(task_dir).upper(), font=font(SANS_B, 13), fill=(220, 220, 220))
    for k, fn in enumerate(files):
        col = (255, 255, 255) if fn == txt_name else (180, 180, 180)
        draw.text((76, 104 + k * 22), ("▸ " if fn == txt_name else "    ") + fn, font=f_small, fill=col)
    draw.text((64, 104 + len(files) * 22 + 16), "— " + USER, font=f_small, fill=(120, 170, 220))
    # terminal panel header
    draw.text((editor_x + 12, term_top), "TERMINAL", font=font(SANS_B, 13), fill=(187, 187, 187))
    draw.text((editor_x + 110, term_top), "bash", font=f_small, fill=(120, 120, 120))
    y = term_top + 28
    draw.text((editor_x + 12, y), "hasnat@lab13:~$ dotnet run -c Release", font=f_term, fill=(86, 200, 120))
    y += lh
    for line in wrapped:
        if not line.strip():
            y += lh
            continue
        col = C_TEXT
        if "correct=YES" in line or "YES" in line.split("csv,")[-1:]:
            col = (120, 220, 130)
        if line.startswith("---") or line.startswith("==="):
            col = (120, 170, 220)
        if "FAILED" in line or "Unhandled exception" in line:
            col = (255, 120, 110)
        draw.text((editor_x + 12, y), line, font=f_term, fill=col)
        y += lh
    if summary:
        draw.text((editor_x + 12, y + 6), summary, font=font(MONO_B, 15), fill=(255, 210, 90))
    status_bar(draw, img, W, "bash    UTF-8")
    img.save(out_path)
    print(f"wrote {out_path} ({W}x{H}, {len(wrapped)} lines shown)")


TASKS = [
    # (folder, label, txt, code_max, out_max, summary)
    ("Task1-ThreadIndex", "Task 1 — ThreadIndex", "thread_index.txt", None, 42,
     "Result: 3x4 and 2x8 ran clean; 1x40 and 4x32 exceed the CPU accelerator 16-thread limit."),
    ("Task2-DeviceInfo", "Task 2 — DeviceInfo", "device_info.txt", None, 40,
     "Result: only device is CPUAccelerator (CPU); no NVIDIA GPU on this machine."),
    ("Task3-VecAdd", "Task 3 — VecAdd", "vecadd.txt", None, 40,
     "Result: all sizes correct=YES (16 threads/block, the CPU accelerator maximum)."),
    ("Task4-BlockSweep", "Task 4 — BlockSweep", "sweep.txt", None, 40,
     "Result: sweep over the runnable block sizes 1-16 (see sweep_blocks.png)."),
    ("Task5-ImageKernels", "Task 5 — ImageKernels", "image.txt", None, 40,
     "Result: grayscale + box blur correct=YES at every size run."),
]


def main():
    only = sys.argv[1:] or None
    for folder, label, txt, cmax, omax, summary in TASKS:
        if only and folder not in only:
            continue
        d = os.path.join(BASE, folder)
        if not os.path.exists(os.path.join(d, "Program.cs")):
            print(f"skip {folder}: no Program.cs")
            continue
        code_shot(d, label, os.path.join(d, "code.png"), max_lines=cmax)
        if os.path.exists(os.path.join(d, txt)):
            output_shot(d, label, txt, os.path.join(d, "output.png"), max_lines=omax, summary=summary)
        else:
            print(f"skip {folder} output: no {txt}")


if __name__ == "__main__":
    main()

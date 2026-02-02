#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_ai_files.py
把 AI 按 “FILES 协议” 输出的内容，安全写入 Obsidian Vault。

支持格式：
FILES
- path: 02_Prompts/Cards/xxx.md
  action: create|update|append
  content: |
    (markdown...)

用法示例：
  python3 tools/apply_ai_files.py --input ai_output.txt --dry-run
  python3 tools/apply_ai_files.py --input ai_output.txt --write
  python3 tools/apply_ai_files.py --input ai_output.txt --write --backup
"""

from __future__ import annotations
import argparse
import difflib
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

ALLOWED_ACTIONS = {"create", "update", "append"}

# 允许写入的顶层目录（防止 AI 写到奇怪地方）
ALLOWED_TOP_DIRS = {
    "00_Dashboard",
    "01_Inbox",
    "02_Prompts",
    "03_Fiction",
    "04_Knowledge",
    "05_Assets",
    "06_Templates",
    "99_Archive",
    "tools",
}

FILES_HEADER_RE = re.compile(r"^\s*FILES\s*$", re.IGNORECASE)

# 解析条目：- path: ... \n  action: ... \n  content: |
ITEM_RE = re.compile(
    r"(?ms)^\s*-\s*path:\s*(?P<path>[^\n]+)\n"
    r"\s*action:\s*(?P<action>[^\n]+)\n"
    r"\s*content:\s*\|\n"
    r"(?P<content>(?:.*?))"
    r"(?=^\s*-\s*path:\s*|\Z)"
)

@dataclass
class FileOp:
    path: str
    action: str
    content: str

def normalize_newlines(s: str) -> str:
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    if not s.endswith("\n"):
        s += "\n"
    return s

def strip_common_indent(block: str) -> str:
    """
    FILES 协议里 content: | 下面通常会整体缩进 4 个空格。
    这里自动去掉“最小公共缩进”，保持内容原样结构。
    """
    lines = block.splitlines(True)
    # 跳过全空行计算缩进
    indents = []
    for ln in lines:
        if ln.strip() == "":
            continue
        m = re.match(r"^(\s+)", ln)
        if m:
            indents.append(len(m.group(1)))
        else:
            indents.append(0)
    if not indents:
        return block
    min_indent = min(indents)
    if min_indent <= 0:
        return block
    out = []
    for ln in lines:
        if ln.strip() == "":
            out.append(ln)
        else:
            out.append(ln[min_indent:])
    return "".join(out)

def parse_files_protocol(text: str) -> List[FileOp]:
    text = normalize_newlines(text)

    # 找到 FILES 头
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if FILES_HEADER_RE.match(ln):
            start = i
            break
    if start is None:
        raise ValueError("找不到 FILES 头（需要单独一行：FILES）")

    rest = "\n".join(lines[start+1:]) + "\n"

    ops: List[FileOp] = []
    for m in ITEM_RE.finditer(rest):
        path = m.group("path").strip()
        action = m.group("action").strip().lower()
        content = m.group("content")
        content = strip_common_indent(content)
        content = normalize_newlines(content)

        if action not in ALLOWED_ACTIONS:
            raise ValueError(f"不支持的 action: {action}（仅支持 {sorted(ALLOWED_ACTIONS)}）")

        ops.append(FileOp(path=path, action=action, content=content))

    if not ops:
        raise ValueError("解析不到任何文件条目。请确认格式：- path/action/content: |")

    return ops

def safe_resolve(vault: Path, relpath: str) -> Path:
    # 去掉引号
    relpath = relpath.strip().strip('"').strip("'")

    # 禁止绝对路径
    if relpath.startswith("/") or re.match(r"^[a-zA-Z]:\\", relpath):
        raise ValueError(f"禁止绝对路径: {relpath}")

    # 规范化路径，防止 ../ 穿越
    p = (vault / relpath).resolve()
    vault_resolved = vault.resolve()

    if not str(p).startswith(str(vault_resolved) + os.sep) and p != vault_resolved:
        raise ValueError(f"疑似路径穿越（不在 vault 内）: {relpath}")

    # 限制顶层目录
    parts = Path(relpath).parts
    if len(parts) == 0:
        raise ValueError("空路径")
    top = parts[0]
    if top not in ALLOWED_TOP_DIRS:
        raise ValueError(f"禁止写入顶层目录: {top}（允许：{sorted(ALLOWED_TOP_DIRS)}）")

    return p

def unified_diff(old: str, new: str, fromfile: str, tofile: str) -> str:
    old_lines = old.splitlines(True)
    new_lines = new.splitlines(True)
    diff = difflib.unified_diff(old_lines, new_lines, fromfile=fromfile, tofile=tofile)
    return "".join(diff)

def apply_op(path: Path, op: FileOp, backup: bool) -> Tuple[str, Optional[str]]:
    """
    返回 (status, diff_or_note)
    status: "create"|"update"|"append"|"skip"
    """
    existed = path.exists()
    old = ""
    if existed:
        old = path.read_text(encoding="utf-8")

    if op.action == "create":
        if existed:
            # create 但已存在：不覆盖（更安全），改为提示
            return ("skip", f"SKIP create: 已存在 {path}")
        new = op.content
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new, encoding="utf-8")
        return ("create", None)

    if op.action == "update":
        if not existed:
            # update 但不存在：按 create 处理更符合直觉
            new = op.content
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(new, encoding="utf-8")
            return ("create", "NOTE update->create: 文件原不存在，已创建")
        new = op.content
        if backup:
            bak = path.with_suffix(path.suffix + ".bak")
            bak.write_text(old, encoding="utf-8")
        path.write_text(new, encoding="utf-8")
        return ("update", unified_diff(old, new, f"a/{op.path}", f"b/{op.path}"))

    if op.action == "append":
        if not existed:
            # append 但不存在：按 create
            new = op.content
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(new, encoding="utf-8")
            return ("create", "NOTE append->create: 文件原不存在，已创建")
        new = old
        if not new.endswith("\n"):
            new += "\n"
        new += op.content
        if backup:
            bak = path.with_suffix(path.suffix + ".bak")
            bak.write_text(old, encoding="utf-8")
        path.write_text(new, encoding="utf-8")
        return ("append", unified_diff(old, new, f"a/{op.path}", f"b/{op.path}"))

    raise ValueError(f"未知 action: {op.action}")

def main():
    ap = argparse.ArgumentParser(description="Apply AI FILES output into Obsidian vault safely.")
    ap.add_argument("--input", "-i", required=True, help="AI 输出文本文件路径（包含 FILES 协议）")
    ap.add_argument("--vault", default=str(Path.home() / "Dev/projects/obsidian-vault"), help="Vault 根目录")
    ap.add_argument("--dry-run", action="store_true", help="只预览将要写入哪些文件，不落盘")
    ap.add_argument("--write", action="store_true", help="实际写入文件（必须显式指定）")
    ap.add_argument("--backup", action="store_true", help="对 update/append 生成 .bak 备份")
    ap.add_argument("--show-diff", action="store_true", help="dry-run 时展示 diff（可能很长）")

    args = ap.parse_args()

    vault = Path(args.vault).expanduser()
    if not vault.exists():
        print(f"❌ Vault 不存在：{vault}", file=sys.stderr)
        sys.exit(1)

    text = Path(args.input).expanduser().read_text(encoding="utf-8")
    ops = parse_files_protocol(text)

    resolved: List[Tuple[FileOp, Path]] = []
    for op in ops:
        p = safe_resolve(vault, op.path)
        resolved.append((op, p))

    # 预览
    print(f"Vault: {vault}")
    print(f"Ops: {len(resolved)}")
    print("-" * 60)

    if args.dry_run or not args.write:
        for op, p in resolved:
            existed = p.exists()
            print(f"[PLAN] {op.action.upper():6}  {op.path}  (exists={existed})")
            if args.show_diff:
                old = p.read_text(encoding="utf-8") if existed else ""
                if op.action == "append" and existed:
                    new = old + ("" if old.endswith("\n") else "\n") + op.content
                else:
                    new = op.content if (op.action in {"create","update"} or not existed) else old
                diff = unified_diff(old, new, f"a/{op.path}", f"b/{op.path}")
                if diff.strip():
                    print(diff)
                else:
                    print("(no diff)")
            print("-" * 60)

        if not args.write:
            print("✅ 这是预览（未写入）。如果确认无误，运行时加 --write")
        return

    # 写入
    if not args.write:
        print("❌ 要写入必须加 --write", file=sys.stderr)
        sys.exit(2)

    for op, p in resolved:
        status = None
        info = None
        if args.dry_run:
            print(f"[DRY] {op.action.upper():6} {op.path}")
            continue

        status, info = apply_op(p, op, backup=args.backup)
        if status == "skip":
            print(f"⚠️  {info}")
        else:
            print(f"✅ {status.upper():6} {op.path}")
            if info and info.startswith("NOTE"):
                print(f"   {info}")
    print("🎉 Done.")

if __name__ == "__main__":
    main()

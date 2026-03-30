# -*- coding: utf-8 -*-
"""
C# 代码预处理工具（正则版，零依赖）
====================================
将 C# 源文件解析为结构化代码块（文件概览、类、方法），
输出 JSON 供 RAG 系统使用。

用法:
    python preprocess_code.py <C#文件或目录路径>
"""
import os
import re
import sys
import json
import argparse

# 默认输出路径（相对于项目根目录）
DEFAULT_OUTPUT = os.path.join(os.path.dirname(__file__), "data", "preprocessed_code.json")


def parse_file_simple(filepath):
    """
    解析单个 C# 文件，提取以下代码块：
      - file:   文件概览（前 1000 字符 + 命名空间）
      - class:  类定义（类名 + 附近 20 行代码）
      - method: 公开方法（方法签名 + 附近 15 行代码）

    参数:
        filepath: C# 源文件路径

    返回:
        list[dict] — 代码块列表
    """
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    blocks = []
    namespace = ""
    basename = os.path.basename(filepath)

    # 1. 提取命名空间
    ns_match = re.search(r"namespace\s+([\w\.]+)", content)
    if ns_match:
        namespace = ns_match.group(1)

    # 2. 文件概览块
    blocks.append(
        {
            "type": "file",
            "name": basename,
            "raw_code": content[:1000],
            "doc_text": f"[文件] {basename}\n[命名空间] {namespace}",
            "file": basename,
        }
    )

    # 3. 逐行扫描，提取类和公开方法
    lines = content.split("\n")
    current_class = ""

    for i, line in enumerate(lines):
        # ---- 匹配类定义 ----
        if "class " in line:
            cls_match = re.search(r"class\s+(\w+)", line)
            if cls_match:
                current_class = cls_match.group(1)
                full_name = f"{namespace}.{current_class}" if namespace else current_class
                blocks.append(
                    {
                        "type": "class",
                        "name": full_name,
                        "raw_code": "\n".join(lines[i : i + 20]),
                        "doc_text": f"[类] {full_name}",
                        "file": basename,
                    }
                )

        # ---- 匹配公开方法 ----
        if current_class and "public" in line and "(" in line and ")" in line:
            method_match = re.search(r"(\w+)\s*\(", line)
            if method_match and "class" not in line:
                m_name = method_match.group(1)
                # 排除关键字误匹配
                if m_name not in ("if", "for", "while", "switch", "catch"):
                    full_m_name = f"{current_class}.{m_name}"
                    start_idx = max(0, i - 2)
                    end_idx = min(len(lines), i + 15)
                    raw_code = "\n".join(lines[start_idx:end_idx])

                    blocks.append(
                        {
                            "type": "method",
                            "name": full_m_name,
                            "raw_code": raw_code,
                            "doc_text": f"[方法] {full_m_name}\n[所属类] {current_class}",
                            "file": basename,
                        }
                    )

    return blocks


def collect_cs_files(path):
    """
    收集指定路径下的所有 .cs 文件。
    如果 path 是文件则直接返回；如果是目录则递归查找。
    """
    if os.path.isfile(path):
        return [path]
    cs_files = []
    for root, _, filenames in os.walk(path):
        for fn in filenames:
            if fn.endswith(".cs"):
                cs_files.append(os.path.join(root, fn))
    return sorted(cs_files)


def main():
    parser = argparse.ArgumentParser(description="C# 代码预处理工具")
    parser.add_argument(
        "input",
        help="C# 源文件路径或包含 .cs 文件的目录路径",
    )
    parser.add_argument(
        "-o", "--output",
        default=DEFAULT_OUTPUT,
        help=f"输出 JSON 文件路径 (默认: data/preprocessed_code.json)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  C# 代码预处理工具")
    print("=" * 60)

    if not os.path.exists(args.input):
        print(f"❌ 找不到路径: {args.input}")
        sys.exit(1)

    # 收集所有 .cs 文件
    files = collect_cs_files(args.input)
    if not files:
        print(f"❌ 未找到 .cs 文件: {args.input}")
        sys.exit(1)
    print(f"📂 找到 {len(files)} 个 C# 文件")

    # 逐文件解析
    all_blocks = []
    for f in files:
        print(f"   解析: {os.path.basename(f)}")
        blocks = parse_file_simple(f)
        all_blocks.extend(blocks)

    # 输出 JSON
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(
            {
                "source_files": [os.path.basename(f) for f in files],
                "total_blocks": len(all_blocks),
                "blocks": all_blocks,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(f"\n✅ 完成！生成 {len(all_blocks)} 个代码块")
    print(f"   输出文件: {args.output}")
    print(f"   下一步请运行: python rag_system.py")


if __name__ == "__main__":
    main()

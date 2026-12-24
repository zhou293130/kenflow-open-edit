#!/usr/bin/env python3
"""KenFlow Open Edit - 100套开源组件极速检索脚本（支持中英文关键词、维度、用法筛选）"""
import argparse
import json
import re
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().parent.parent / "catalog" / "open_100_catalog.json"

def load_items():
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return data["items"] if isinstance(data, dict) else data

def score_item(item, tokens):
    if not tokens:
        return 1
    hay_title = f"{item['code']} {item['name']}".lower()
    hay_tags = " ".join(item.get("tags", [])).lower()
    hay_desc = f"{item.get('desc','')} {item.get('usage','')} {item.get('category','')}".lower()
    score = 0
    for tok in tokens:
        if tok in hay_title:
            score += 5
        if tok in hay_tags:
            score += 4
        if tok in hay_desc:
            score += 2
    if item.get("dimension") == "2.5D":
        score += 1  # slight boost to showcase spatial contrast when matched
    return score

def main():
    ap = argparse.ArgumentParser(description="Search KenFlow 100 open-source motion components")
    ap.add_argument("--query", "-q", default="", help="Keywords e.g. '数据 对比 字幕'")
    ap.add_argument("--dim", default="all", choices=["all", "2D", "2.5D"], help="Filter by dimension")
    ap.add_argument("--limit", "-n", type=int, default=8, help="Max results")
    ap.add_argument("--json", action="store_true", help="Output JSON for agent consumption")
    args = ap.parse_args()

    items = load_items()
    if args.dim != "all":
        items = [x for x in items if x.get("dimension") == args.dim]

    tokens = [t.lower() for t in re.split(r"[\s,，、/+]+", args.query.strip()) if t.strip()]
    scored = []
    for it in items:
        s = score_item(it, tokens)
        if not tokens or s > 0:
            scored.append((s, it))
    scored.sort(key=lambda x: (-x[0], x[1]["code"]))
    top = [x[1] for x in scored[: args.limit]]

    if args.json:
        print(json.dumps({"matched": len(scored), "results": top}, ensure_ascii=False, indent=2))
        return

    print(f"=== KenFlow 开源组件检索：匹配 {len(scored)} 项（展示前 {len(top)} 项）===")
    for idx, it in enumerate(top, 1):
        print(f"{idx:2d}. [{it['dimension']:4s}] {it['code']:30s} | {it['name']}")
        tp = it.get("template_path", "")
        tp_note = f" | 源码: {tp}" if tp else ""
        print(f"    用法: {it['usage']}{tp_note}")
        print(f"    简介: {it.get('desc','')[:72]}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""KenFlow Open Edit - 分镜硬闸门校验（防瞎编编号 / 防PPT长死停 / 核对时长与2.5D起伏）"""
import argparse
import json
import sys
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().parent.parent / "catalog" / "open_100_catalog.json"

def main():
    ap = argparse.ArgumentParser(description="Validate KenFlow storyboard plan.json")
    ap.add_argument("--plan", required=True, help="Path to plan.json")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    if not plan_path.exists():
        print(f"[FAIL] 分镜文件不存在: {plan_path}")
        sys.exit(1)

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = catalog["items"] if isinstance(catalog, dict) else catalog
    valid_map = {x["code"]: x for x in items}

    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    shots = plan.get("shots", [])
    errors = []
    warnings = []

    if not shots:
        errors.append("shots 列表为空，至少需要 1 个分镜。")

    total_dur = 0.0
    dim_counts = {"2D": 0, "2.5D": 0}
    used_codes = set()

    for idx, shot in enumerate(shots, 1):
        sid = shot.get("id", f"shot_{idx:02d}")
        code = str(shot.get("component", "")).strip()
        dur = float(shot.get("duration", 0))
        headline = str(shot.get("headline", "")).strip()

        if code not in valid_map:
            errors.append(f"镜 {sid}: 组件编号 `{code}` 不在 100 套开源库中！请先运行 kenflow_search.py 选真实编号。")
        else:
            dim = valid_map[code]["dimension"]
            dim_counts[dim] = dim_counts.get(dim, 0) + 1
            used_codes.add(code)

        if dur < 1.2:
            errors.append(f"镜 {sid}: 时长 {dur}s 过短（建议 >= 1.5s 保证读清）。")
        elif dur > 8.0:
            errors.append(f"镜 {sid}: 时长 {dur}s 过长（>8s 极易产生 PPT 死停感，请拆成两镜）。")
        elif dur > 5.0:
            warnings.append(f"镜 {sid}: 时长 {dur}s 偏长，建议确保画面有连续推进或拆镜。")

        if not headline:
            errors.append(f"镜 {sid}: 缺少主标题 headline。")
        elif len(headline) > 22:
            warnings.append(f"镜 {sid}: 主标题 {len(headline)} 字偏长，建议精简至 14 字以内。")

        total_dur += max(0.0, dur)

    if len(shots) >= 3 and dim_counts.get("2.5D", 0) == 0:
        warnings.append("全片尚未使用 2.5D 立体组件，建议在核心结论段选用 1 款 2.5D 组件提升层次感。")

    print(f"=== KenFlow 分镜闸门校验：{plan_path.name} ===")
    print(f"分镜数: {len(shots)} | 预计总时长: {total_dur:.1f}s | 2D: {dim_counts['2D']} 镜 | 2.5D: {dim_counts['2.5D']} 镜 | 独立组件: {len(used_codes)} 款")
    for w in warnings:
        print(f"  [WARN] {w}")
    for e in errors:
        print(f"  [FAIL] {e}")

    if errors:
        print("结果: FAIL（请先修复以上错误再渲染）")
        sys.exit(2)
    print("结果: PASS（分镜结构、组件来源与防PPT节奏全部合规，可以渲染！）")

if __name__ == "__main__":
    main()

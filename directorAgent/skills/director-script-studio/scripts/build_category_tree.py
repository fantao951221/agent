#!/usr/bin/env python3
"""
Build references/category_tree.json from references/echotik_sales_category.txt.

The tree file is used by find_category_path.py for fast lookups without re-parsing
the large Python-literal source file on every run.
"""
import ast
import json
import re
import sys
from pathlib import Path


def parse_level_lists(content: str) -> list:
    all_categories = []
    matches = re.finditer(r"LEVEL_\d+_CATEGORIES\s*=\s*(\[.*?\])", content, re.DOTALL)
    for match in matches:
        list_content = match.group(1)
        try:
            categories = ast.literal_eval(list_content)
            if isinstance(categories, list):
                all_categories.extend(categories)
        except (ValueError, SyntaxError):
            continue
    return all_categories


def build_tree(categories: list) -> dict:
    by_id = {}
    children_by_parent = {}

    for item in categories:
        raw_cid = item.get("category_id")
        if raw_cid is None or raw_cid == "":
            continue
        cid = str(raw_cid)
        raw_pid = item.get("parent_id")
        pid = "0" if raw_pid in (None, "", "0", 0) else str(raw_pid)
        by_id[cid] = {
            "category_id": cid,
            "category_name": item.get("category_name", ""),
            "parent_id": pid,
            "category_level": str(item.get("category_level", "")),
            "language": item.get("language", ""),
        }
        # Skip self-parent edges (avoids cycles under node "0" and similar rows)
        if cid != pid:
            children_by_parent.setdefault(pid, []).append(cid)

    nodes = {}
    for cid, meta in by_id.items():
        kids = sorted(
            children_by_parent.get(cid, []),
            key=lambda x: by_id[x]["category_name"].lower(),
        )
        nodes[cid] = {**meta, "children": kids}

    root_ids = sorted(
        [cid for cid, m in by_id.items() if m.get("parent_id") == "0"],
        key=lambda x: by_id[x]["category_name"].lower(),
    )

    # name -> id (last wins on duplicate names, same as legacy find_category_path)
    name_to_id = {}
    for item in categories:
        cid = item.get("category_id")
        name = item.get("category_name")
        if cid is not None and cid != "" and name:
            name_to_id[name.strip().lower()] = str(cid)

    # Full nested tree for browsing / LLM context (roots → recursive children).
    # `ancestors` prevents infinite recursion if a cycle still exists in source data.
    def nested_subtree(cid: str, ancestors: frozenset):
        if cid in ancestors or cid not in nodes:
            return None
        n = nodes[cid]
        next_anc = ancestors | {cid}
        child_nodes = []
        for ch in n["children"]:
            sub = nested_subtree(ch, next_anc)
            if sub is not None:
                child_nodes.append(sub)
        return {
            "category_id": cid,
            "category_name": n["category_name"],
            "category_level": n["category_level"],
            "children": child_nodes,
        }

    tree = []
    for rid in root_ids:
        sub = nested_subtree(rid, frozenset())
        if sub is not None:
            tree.append(sub)

    # Depth from edges (not from category_level strings) — should be 3 for Echotik taxonomy.
    def _max_depth(sub: dict, d: int = 1) -> int:
        ch = sub.get("children") or []
        if not ch:
            return d
        return max(_max_depth(c, d + 1) for c in ch)

    tree_depth = max((_max_depth(t) for t in tree), default=0)
    level_counts: dict[str, int] = {}
    for n in nodes.values():
        lv = str(n.get("category_level") or "")
        level_counts[lv] = level_counts.get(lv, 0) + 1

    # Put nested `tree` before flat `nodes` so the file reads as a hierarchy first.
    return {
        "version": 2,
        "tree_depth": tree_depth,
        "level_counts": level_counts,
        "tree": tree,
        "root_ids": root_ids,
        "nodes": nodes,
        "name_to_id": name_to_id,
    }


def main():
    root = Path(__file__).resolve().parent.parent
    src = root / "references" / "echotik_sales_category.txt"
    out = root / "references" / "category_tree.json"

    if not src.is_file():
        print(f"Error: missing source file {src}", file=sys.stderr)
        sys.exit(1)

    content = src.read_text(encoding="utf-8")
    categories = parse_level_lists(content)
    if not categories:
        print("Error: no categories parsed from source", file=sys.stderr)
        sys.exit(1)

    data = build_tree(categories)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out} ({len(data['nodes'])} nodes, {len(data['root_ids'])} roots)")


if __name__ == "__main__":
    main()

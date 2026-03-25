import json
import sys
from pathlib import Path


def _skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_category_data():
    """
    Load category tree from references/category_tree.json (preferred).
    Regenerate with: python scripts/build_category_tree.py
    """
    root = _skill_root()
    tree_path = root / "references" / "category_tree.json"
    if tree_path.is_file():
        try:
            data = json.loads(tree_path.read_text(encoding="utf-8"))
            nodes = data.get("nodes") or {}
            name_to_id = data.get("name_to_id") or {}
            if nodes and name_to_id:
                return nodes, name_to_id, None
        except (json.JSONDecodeError, OSError) as e:
            return None, None, f"Error: could not read category tree: {e}"
    return None, None, (
        "Error: category_tree.json not found or empty. Run "
        "`python scripts/build_category_tree.py` from the skill directory first."
    )


def find_full_category_path(start_category_name: str) -> str:
    """Resolve display path and first/second/third category IDs for API use."""
    nodes, name_to_id, error = load_category_data()
    if error:
        return json.dumps({"error": error}, ensure_ascii=False)

    try:
        key = start_category_name.strip().lower()
        start_id = name_to_id.get(key)
        if not start_id:
            return json.dumps(
                {"error": f"Category not found: '{start_category_name}'."},
                ensure_ascii=False,
            )

        path_objects = []
        current_id = start_id
        seen = set()
        while current_id and current_id not in seen:
            seen.add(current_id)
            node = nodes.get(current_id)
            if not node:
                break
            path_objects.append(node)
            parent_id = node.get("parent_id") or "0"
            if parent_id in ("0", "", None):
                break
            current_id = parent_id

        path_objects.reverse()

        while len(path_objects) < 3:
            path_objects.insert(0, None)

        result = {
            "display_path": " > ".join(
                n["category_name"] for n in path_objects if n
            ),
            "firstCategoryId": path_objects[0]["category_id"] if path_objects[0] else None,
            "secondCategoryId": path_objects[1]["category_id"] if path_objects[1] else None,
            "thirdCategoryId": path_objects[2]["category_id"] if path_objects[2] else None,
        }
        return json.dumps(result, indent=4, ensure_ascii=False)

    except Exception as e:
        return json.dumps({"error": f"Path lookup failed: {e}"}, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.stdout.reconfigure(encoding="utf-8")
        print(
            json.dumps(
                {"error": 'Usage: python find_category_path.py "<category name>"'},
                ensure_ascii=False,
            )
        )
        sys.exit(1)

    category_name_input = sys.argv[1]
    sys.stdout.reconfigure(encoding="utf-8")
    print(find_full_category_path(category_name_input))

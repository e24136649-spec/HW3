import os
import csv
from dataclasses import dataclass
from typing import Optional, List, Dict, Tuple

HAS_DRAW = True
try:
    import networkx as nx
    import matplotlib.pyplot as plt
except Exception:
    HAS_DRAW = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.join(BASE_DIR, "input3.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "output3.csv")


@dataclass
class Node:
    val: str
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def build_tree(preorder: List[str], inorder: List[str]) -> Optional[Node]:

    idx = {v: i for i, v in enumerate(inorder)}
    it = iter(preorder)

    def helper(l: int, r: int) -> Optional[Node]:
        if l > r:
            return None
        root_val = next(it)
        mid = idx[root_val]
        root = Node(root_val)
        root.left = helper(l, mid - 1)
        root.right = helper(mid + 1, r)
        return root

    return helper(0, len(inorder) - 1)


def postorder(root: Optional[Node]) -> List[str]:
    res: List[str] = []

    def dfs(n: Optional[Node]):
        if not n:
            return
        dfs(n.left)
        dfs(n.right)
        res.append(n.val)

    dfs(root)
    return res

def _add_edges(root: Optional[Node], G):
    if not root:
        return
    if root.left:
        G.add_edge(root.val, root.left.val)
        _add_edges(root.left, G)
    if root.right:
        G.add_edge(root.val, root.right.val)
        _add_edges(root.right, G)


def _positions_by_inorder(root: Optional[Node], inorder: List[str]) -> Dict[str, Tuple[float, float]]:
    inorder_index = {v: i for i, v in enumerate(inorder)}
    pos: Dict[str, Tuple[float, float]] = {}

    def dfs(n: Optional[Node], depth: int):
        if not n:
            return
        pos[n.val] = (inorder_index[n.val], -depth)
        dfs(n.left, depth + 1)
        dfs(n.right, depth + 1)

    dfs(root, 0)
    return pos


def draw_tree_png(root: Optional[Node], inorder: List[str], out_png: str):
    if not HAS_DRAW or not root:
        return
    G = nx.DiGraph()
    _add_edges(root, G)
    pos = _positions_by_inorder(root, inorder)

    plt.figure(figsize=(10, 5))
    nx.draw(G, pos, with_labels=True, arrows=False, node_size=1200, font_size=12)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_png, dpi=200)
    plt.close()

def _split_tokens(s: str) -> List[str]:

    s = s.strip()
    s = s.strip("[](){}")
    s = s.replace(",", " ")
    tokens = [t for t in s.split() if t]
    return tokens


def read_cases_from_input3(path: str):

    cases = []

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        lines = []
        for row in reader:
            if not row:
                continue

            s = " ".join([c.strip() for c in row if c is not None]).strip()
            if s:
                lines.append(s)

    i = 0
    while i < len(lines):
        if lines[i].startswith("#"):
            tag = lines[i].strip()
            if i + 2 >= len(lines):
                raise ValueError(f"{tag} missing preorder/inorder lines.")
            preorder = [x.strip() for x in lines[i + 1].replace(",", " ").split() if x.strip()]
            inorder  = [x.strip() for x in lines[i + 2].replace(",", " ").split() if x.strip()]
            cases.append((tag, preorder, inorder))
            i += 3
        else:
            i += 1

    if not cases:
        raise ValueError("No cases found. Make sure input3.csv contains lines like #1 followed by 2 traversal lines.")
    return cases

    def flush():
        nonlocal current_tag, preorder, inorder
        if current_tag and preorder is not None and inorder is not None:
            cases.append((current_tag, preorder, inorder))
        preorder = None
        inorder = None

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            row = [c.strip() for c in row if c is not None]
            if len(row) == 0 or (len(row) == 1 and row[0] == ""):
                continue

            if row[0].startswith("#"):
                flush()
                current_tag = row[0]
                continue

            key = row[0].lower()
            rest = " ".join(row[1:]) if len(row) > 1 else ""
            if key.startswith("preorder"):
                preorder = _split_tokens(rest)
            elif key.startswith("inorder"):
                inorder = _split_tokens(rest)

    flush()

    if not cases:
        raise ValueError("No valid cases found in input3.csv. Please check the format (#1/#2 + preorder/inorder lines).")

    return cases


def main():
    cases = read_cases_from_input3(INPUT_FILE)

    with open(OUTPUT_FILE, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["case", "result"])

        for case_tag, pre, ino in cases:
            root = build_tree(pre, ino)
            post = postorder(root)

            post_str = "Postorder: [" + ", ".join(post) + "]"

            writer.writerow([case_tag, post_str])

            png_path = os.path.join(BASE_DIR, f"{case_tag}.png")
            draw_tree_png(root, ino, png_path)

    print(f"Done. Wrote {OUTPUT_FILE}.")
    if not HAS_DRAW:
        print("Note: networkx/matplotlib not installed, so PNG drawing was skipped.")


if __name__ == "__main__":
    main()

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

LOG_PATH = Path(__file__).resolve().parents[2] / "submissions_log.json"


def count_solved_problems(log_path):
    entries = json.loads(Path(log_path).read_text(encoding="utf-8"))
    return len({entry["slug"] for entry in entries})


def create_badge(count):
    text = f"{count} LeetCode Problems Solved"
    fig, ax = plt.subplots(figsize=(6, 1.5))
    ax.set_xlim(0, 6); ax.set_ylim(0, 1.5); ax.axis("off")
    rect = FancyBboxPatch((0, 0), 6, 1.5, boxstyle="round,pad=0.3",
                          linewidth=2, edgecolor="#e7c8dd", facecolor="#fcefee")
    ax.add_patch(rect)
    ax.text(3, 0.75, text, fontsize=18, ha="center", va="center",
            color="#6c4675", weight="bold")
    with plt.rc_context({"svg.hashsalt": "leetabhyas", "svg.fonttype": "none"}):
        fig.savefig("badge.svg", format="svg", bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)

if __name__ == "__main__":
    count = count_solved_problems(LOG_PATH)
    print(f"Counted {count} unique solved problems from the review log")
    create_badge(count)

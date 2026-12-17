#!/usr/bin/env python3
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade


def write_report(report):
    os.makedirs("/out", exist_ok=True)
    with open("/out/reward.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


def main():
    part_path = grade.PART_PATH
    if not os.path.isfile(part_path):
        write_report({
            "reward": 0.0,
            "strict_pass": False,
            "failure_category": "no_answer_file",
            "checks": [],
        })
        return

    try:
        checks = grade.grade(part_path)
    except Exception as exc:
        write_report({
            "reward": 0.0,
            "strict_pass": False,
            "failure_category": "build_failed",
            "error": str(exc),
            "checks": [],
        })
        return

    reward = sum(c["weight"] for c in checks if c["pass"])
    strict_pass = all(c["pass"] for c in checks)
    write_report({
        "reward": round(reward, 6),
        "strict_pass": strict_pass,
        "failure_category": None if strict_pass else "wrong_answer",
        "checks": [
            {
                "name": c["id"],
                "passed": c["pass"],
                "measured": c["measured"],
                "weight": c["weight"],
            }
            for c in checks
        ],
    })


if __name__ == "__main__":
    main()

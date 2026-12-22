"""予想の判定（design.md「予想の判定」の節）。

使い方:
    python prediction_check.py results.json

results.json の形:
    {"Random": [..], "High conf.": [..], "Policy": [..]}  # 正解率 0〜100、各3回
"""

import json
import statistics
import sys

# ---- 設定（design.md「判定のルール」）----
N_RUNS = 3          # 各順序の回数
FAR_POINTS = 10.0   # 「結構離れた」とみなす平均の差（ポイント）

RANDOM = "Random"
HIGH = "High conf."
POLICY = "Policy"
ORDERS = (RANDOM, HIGH, POLICY)


def summarize(runs):
    """平均と標準偏差（n−1 で割る）。"""
    return statistics.mean(runs), statistics.stdev(runs)


def beats(a, b):
    """A が B に「勝った」：平均の差が、2つの標準偏差の大きい方より大きい。"""
    mean_a, sd_a = summarize(a)
    mean_b, sd_b = summarize(b)
    return mean_a - mean_b > max(sd_a, sd_b)


def far(a, b):
    """A が B から「結構離れた」：勝った上で、平均の差が FAR_POINTS 以上。"""
    return beats(a, b) and statistics.mean(a) - statistics.mean(b) >= FAR_POINTS


def judge(results):
    """外れの条件と予想の中身を判定して dict で返す。"""
    for name in ORDERS:
        if len(results[name]) != N_RUNS:
            raise ValueError(f"{name} は {N_RUNS} 回分の結果が必要（{len(results[name])} 回分あった）")

    r, h, p = results[RANDOM], results[HIGH], results[POLICY]

    no_difference = not any(
        beats(x, y)
        for x, y in [(p, h), (h, p), (h, r), (r, h), (p, r), (r, p)]
    )
    # (条件, 起きたか, 起きたら外れか)
    conditions = [
        ("High conf. が Policy に勝った", beats(h, p), True),
        ("3つの差が、回ごとのばらつきより小さかった", no_difference, False),
        ("High conf. が Random に大きく勝った", far(h, r), False),
    ]
    missed = any(occurred and is_miss for _, occurred, is_miss in conditions)

    claims = [
        ("順位：Policy ＞ High conf. ＞ Random", beats(p, h) and beats(h, r)),
        ("Policy が High conf. と Random の両方から結構離れた", far(p, h) and far(p, r)),
        ("High conf. と Random が近い", not beats(h, r) and not beats(r, h)),
    ]

    return {
        "summary": {name: summarize(results[name]) for name in ORDERS},
        "conditions": conditions,
        "missed": missed,
        "claims": claims,
    }


def report(result):
    lines = ["## 平均 ± 標準偏差"]
    for name, (mean, sd) in result["summary"].items():
        lines.append(f"- {name}: {mean:.2f} ± {sd:.2f}")

    lines.append("\n## 外れの条件")
    for text, occurred, is_miss in result["conditions"]:
        if occurred:
            lines.append(f"- {text}：起きた → {'外れ' if is_miss else '外れではない'}")
        else:
            lines.append(f"- {text}：起きなかった")
    lines.append(f"\n全体：{'外れ' if result['missed'] else '外れではない'}")

    lines.append("\n## 予想の中身")
    for text, holds in result["claims"]:
        lines.append(f"- {text}：{'成り立った' if holds else '成り立たなかった'}")
    return "\n".join(lines)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        print(report(judge(json.load(f))))


import argparse
import json
import re
import math
import pandas as pd

# Paths
CSV_PATH = "roadsafetygpt_interventions_seed.csv"

# Simple normalization
def norm(s):
    return re.sub(r"[^a-z0-9 ]+", " ", str(s).lower()).strip()

def token_set(s):
    return set([t for t in norm(s).split() if t])

# Very lightweight scoring (no external ML deps)
def score_record(rec, road_type, issue, environment):
    # Fields to examine
    fields = {
        "problem": rec.get("problem_category",""),
        "desc": rec.get("description","") + " " + rec.get("design_notes",""),
        "app": rec.get("road_type_applicability",""),
        "env": rec.get("environmental_factors",""),
        "tags": rec.get("tags",""),
    }
    t_issue = token_set(issue)
    t_env = token_set(environment)
    t_rt = token_set(road_type)

    # token sets
    sets = {k: token_set(v) for k,v in fields.items()}

    # Weighted Jaccard-esque overlaps
    def overlap(a, b):
        if not a or not b: return 0.0
        inter = len(a & b)
        uni = len(a | b)
        return inter / uni if uni else 0.0

    s_issue = 0.35 * max(
        overlap(t_issue, sets["problem"]),
        overlap(t_issue, sets["desc"]),
        overlap(t_issue, sets["tags"]),
    )
    s_env = 0.25 * max(
        overlap(t_env, sets["env"]),
        overlap(t_env, sets["desc"]),
        overlap(t_env, sets["tags"]),
    )
    s_rt = 0.25 * max(
        overlap(t_rt, sets["app"]),
        overlap(t_rt, sets["desc"]),
        overlap(t_rt, sets["tags"]),
    )

    # Small boosts for India-fit (presence of known refs) and deployability
    india_fit = 0.05 if "irc" in norm(rec.get("source_ref","")) or "morth" in norm(rec.get("source_ref","")) else 0.0

    deploy = 0.0
    cost = norm(rec.get("cost_level",""))
    timei = norm(rec.get("time_to_implement",""))
    if "low" in cost or "weeks" in timei:
        deploy += 0.05
    elif "medium" in cost:
        deploy += 0.03

    impact = 0.10 if "reduction" in norm(rec.get("expected_effect","")) else 0.05

    return s_issue + s_env + s_rt + india_fit + deploy + impact

def recommend(road_type, issue, environment, topk=3):
    df = pd.read_csv(CSV_PATH)
    records = df.to_dict(orient="records")
    for r in records:
        r["_score"] = score_record(r, road_type, issue, environment)
    recs = sorted(records, key=lambda x: x["_score"], reverse=True)
    primary = recs[:topk]
    alts = recs[topk: topk+3]

    # Assemble constrained output
    out = {
        "inputs": {
            "road_type": road_type,
            "safety_issue": issue,
            "environment": environment
        },
        "recommendations": [],
        "alternatives_considered": [],
        "assumptions": [],
        "implementation_checklist": []
    }

    for r in primary:
        out["recommendations"].append({
            "id": r["id"],
            "intervention_name": r["intervention_name"],
            "why_this_works": r["description"],
            "design_snippet": r["design_notes"],
            "expected_effect": r.get("expected_effect",""),
            "cost_level": r.get("cost_level",""),
            "time_to_implement": r.get("time_to_implement",""),
            "source_ref": r.get("source_ref",""),
            "source_quote": r.get("source_quote",""),
            "_score": round(r["_score"], 3)
        })

    for r in alts:
        out["alternatives_considered"].append({
            "id": r["id"],
            "reason_not_primary": "Lower context match score",
            "_score": round(r["_score"], 3)
        })

    # Heuristic checklist based on common fields
    # Pull bullets from top-1
    if primary:
        top = primary[0]
        dn = str(top.get("design_notes",""))
        # Split simple sentences/clauses
        parts = re.split(r"[.;]+", dn)
        bullets = [p.strip() for p in parts if p.strip()]
        out["implementation_checklist"] = bullets[:6]

    return out

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--road_type", required=True, help="e.g., NH, SH, Urban, Rural")
    parser.add_argument("--issue", required=True, help="e.g., run-off-road at curves, pedestrian near school")
    parser.add_argument("--environment", required=True, help="e.g., wet, fog, night, urban market area")
    parser.add_argument("--topk", type=int, default=3)
    args = parser.parse_args()

    result = recommend(args.road_type, args.issue, args.environment, args.topk)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()


# ROADSAFTEYGPT — Hackathon 2025 Submission

This repo contains a **judges-ready** implementation of the Road Safety Intervention GPT (Topic 3) per the NRSH 2025 rulebook. It uses a curated, India-specific intervention database and a retrieval-first ranking to output **grounded** recommendations with **explicit citations**.

## How it satisfies the Rulebook
- **Inputs**: Curated database; prompt accepts road type, safety issue, and environment. fileciteturn1file0
- **Outputs**: Recommended interventions **with explanation and database reference** included in the JSON (source_ref + quote). fileciteturn1file0
- **Evaluation**:
  - *Relevance*: Hybrid scoring aligns issue, road type, environment with interventions.
  - *Comprehensiveness*: Includes expected effect, cost, time, and implementation checklist.
  - *Explainability*: Response **always** carries `source_ref` and a short `source_quote` from the record.

## Files
- `app.py` — CLI (and Streamlit-ready) app that reads the intervention CSV and returns grounded JSON.
- `../roadsafetygpt_interventions_seed.csv` — curated seed DB (15 items) with IRC/MoRTH/NCRB references.
- `testcases.json` — judge demos you can run live.
- `prompt_template.txt` — constrained output schema for any LLM wrapper (if you connect one).

## Run (CLI)
```bash
python app.py --road_type "NH" --issue "run-off-road at curves" --environment "wet"
```

## Example (School zone on urban collector)
```bash
python app.py --road_type "Urban" --issue "pedestrian conflicts near school" --environment "daytime"
```

## Optional: Wrap with Streamlit
Create `streamlit_app.py` from `app.py` logic and add simple widgets (selectboxes for road type, safety issue, environment). Display JSON plus pretty cards. (Omitted here to keep submission minimal and offline-ready.)

## Notes
- The seed DB cites: IRC:103–2012 (Pedestrian Facilities), NCRB ADSI 2022, and MoRTH Road Accidents in India 2023.
- You can expand the CSV to 50+ items using the same schema.

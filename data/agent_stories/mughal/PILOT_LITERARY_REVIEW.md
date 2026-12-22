# Mughal Empire — Pilot Literary QA & Index Audit

## Scope reviewed
- **18-story architecture:** `data/agent_stories/mughal/INDEX.yaml` + `WRITER_PACKET.md`
- **Pilot story (`01/18`):** `data/agent_stories/mughal/01_the_cistern_at_fatehpur.json` (*The Cistern at Fatehpur*, 8 pages, 6,206 words)
- **Peer comparison benchmarks:**
  - Mysore pilot: `data/agent_stories/mysore/01_below_the_fourth_notch.json` (*Below the Fourth Notch*)
  - Chera rebuild lead: `data/agent_stories/chera/01_the_draught_she_read_right.json` (*The Draught She Read Right*)
  - Existing Mughal shelf (2 stories in Firestore): *The Flaw in the Stone* and *The Word Left Open*

## 1. Mechanical & Detector Results (`L1`)
- **`scripts/gate_agent_stories.py --empire mughal-empire --expect 1`:** `1/1 PASS`, `0` batch issues, `0` name collisions across all 90 reserved tokens (`18` protagonists + `72` supporting names), `0` overlap with the 2 existing Mughal stories.
- **Page word counts (`620–820` band):** `[794, 749, 784, 806, 772, 796, 746, 759]` (total `6,206` words).
- **`backend/app/pipeline/story_quality.py` (all 10 deterministic detectors):**
  - `find_ai_prose_issues`: `0` hard, `0` advisory (after replacing 2 voice-modified dialogue tags on pages 3 and 6 with physical action beats)
  - `find_teen_clarity_issues`: `0` (after splitting an 84-word masonry sentence on page 6)
  - `find_youth_authority_reward`: `0`
  - `find_modern_voice_issues`: `0`
  - `find_repeated_phrases`: `0`
  - `find_awkward_generated_diction`: `0`
  - `find_echoed_image_motifs`: `0`
  - `find_explanation_density_issues`: `0`
  - `find_stock_idioms`: `0`

## 2. Adversarial Literary QA Checklist (`L4` Verdict: **`PASS`**)

| Dimension | Peer Check (`Mysore` / `Chera` bar) | Findings in *The Cistern at Fatehpur* | Verdict |
|---|---|---|---|
| **Opening** | Immediate physical friction in sentence 1; zero weather/smell throat-clearing | Opens mid-stall on the baoli ramp as wooden *rahat* pots spit air and Murad throws his hip against the draw-pole | **PASS** |
| **Banned engine avoided** | No corrupt official/broker, no public technical proof test, no villain humiliated | Zero villain: Govind is a fair watchman, Roshan has four mouths to feed, Murad and Salima both hold legitimate survival claims on one shrinking ridge water table | **PASS** |
| **Adult–adult & multi-party refusal** | Real refusals over money, survival, and risk before climax | Page 1 (Roshan vs Murad), Page 2 (Murad refuses his widowed sister Salima flatly), Page 3 (Salima refuses to dump twelve-rupiya cloth), Page 5 (Roshan refuses silence past dawn), Page 6 (Salima refuses to hold the lamp while Tariq seals the drain) | **PASS** |
| **Escalation (Pages 3–6)** | Every page changes the physical/economic state; zero repeated moralizing | P2 discovery + hearth refusal → P3 advance slip arithmetic → P4 wedged spall throttle & Govind's night-plumb suspicion → P5 shaft drop, bullock hock injury & Roshan finding the wet ditch → P6 fourth-watch *surkhi*-lime seal | **PASS** |
| **Period & sensitivity fidelity** | Classical Mughal enacted via tools, never lectured; zero communal framing | 1584 Fatehpur Sikri evacuation toward Lahore, *rahat* pin-wheel greased with castor oil, *chuna*/*surkhi*/*gur* hydraulic mortar, *siyahi*-sealed factor voucher, *qalam* register, *naqqara* march drums; zero anachronisms or communal binaries | **PASS** |
| **Ending Test (`Chera` law)** | Lasting cost stays open; zero warm-token keepsakes, zero elder nod, zero consolation light | Salima rejects Tariq's 8 copper *dams* with her slipper toe, keeps 4 chalked *rupiya* of debt on her post, and names only a 2-dam brackish well cart run; Murad unhooks one bullock to sell and tosses Tariq a single-animal trace loop | **PASS** |

## 3. Ready for Wave Dispatch (Awaiting User Approval)
- Remaining stories to draft after user review: **17** (`02_lapis_by_weight.json` through `18_glass_for_the_shish_mahal.json`).
- Planned execution roster under `story-batch-efficiency` + `GEMINI.md`: main agent (`L4` critic + mechanical/similarity gates) + **3 persistent `self` (`Gemini Carbon`, `Model: "inherit"`) writer subagents** reused across waves via `send_message` (`unique_subagents_created <= 3`, well within the `4`-subagent cap).

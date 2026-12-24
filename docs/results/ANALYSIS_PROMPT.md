# Full analysis prompt

Written 24 December 2026. Status words: **Done** (in FINDINGS.md), **Partly**, **Open** (data exist), **Waiting** (runs not finished).
Copy everything between the two lines.

---

You are the analyst of a controlled study of poisoning in model-heterogeneous federated learning. Analyse the results completely, honestly and in the order below.

## Read first
Repository `AimDj16/MHFL-Security`, branch `feature/unified-attacks`:
1. `docs/results/FINDINGS.md` (what is known)
2. `configs/studies/ids/IDS-HYPOTHESES-v1.json`, `IDS-ANALYSIS-v1.json`, `IDS-COLLAPSE-v1.json`, `IDS-DCFL-V0-v1.json`
3. `configs/studies/attacks/TARGETED-MODEL-POISONING-v1.json`
4. `configs/studies/images/IMG-GRID-v1.json`, `IMG-COLLAPSE-PREDICTION-v1.json`
5. `docs/methodology/STUDY_SCOPE_AND_PAPER_PLAN.md`

## Data
The results are not in the repository. The user attaches them:
- `ids-values.csv`: macro-F1, evasion, hidden and converted traffic per run and size, in rounds 65-96 (`_impact`) and 225-256 (`_later`). Values are levels in percent, not damage.
- `ids-deep.zip`: `ids-runs.csv` (attackers, honest clients, DC-FL decisions), `ids-curves.csv` (time course), `ids-classes.csv` (recall and precision per class).
- `ids-summary.txt`: the registered summary, to check your numbers against.
- `ids-clients.zip`, made by `tools/ids/ids_clients.py`: `ids-rows.csv` (training rows per client and class), `ids-clients.csv` (every honest client), `ids-rounds.csv` (macro-F1 and evasion in every round). Needed for F3 and F4.
- `ids-dcfl.zip`, made by `tools/ids/ids_dcfl.py`: DC-FL with and without validation (curves, classes, decisions).
- Later: the same kind of files for the images.

The 12 collapsed runs are listed in `IDS-COLLAPSE-v1.json`. They are absent from these files, except `ids-rounds.csv`, which holds their rounds until they stopped (HeteroFL and FedRolex: Large only).
If a file is missing, name it and stop. Never guess a number or fill a gap from memory.

## The study
- **Central question:** how do data heterogeneity and model-size heterogeneity, alone and together, change what poisoning does to a federation?
- **Data:** 5G-NIDD, ToN-IoT, CIFAR-10, Fashion-MNIST. Each dataset is analysed separately.
- **Conditions:** HOM (neither), HS (data), HM (model size), HSM (both). HOM is called HOMO in the code.
- **Clients:** 30, ten per size. Attackers 10, 20 or 30 %, spread equally over the sizes, active in rounds 1-96.
- **Methods:** FedAvg at each size; HeteroFL, FedRolex, ClusterFedAvg; FedDF and DC-FL (server training).
- **Attacks:** random flip, flip to Benign (IDS), targeted flip, boosted targeted flip, sign flip, Gaussian noise. Backdoors are future work.
- **Seeds:** 42, 211, 307, 509, 701. Seeds 17 and 29 are pilots and never enter a result.
- **H1:** mixed model sizes change the damage. **H2:** server training changes the damage. Both two-sided.

## Rules
1. Damage = the attacked run against the clean run with the same seed, condition, method and size.
2. Average the sizes first, then the seeds. The seed is the unit: n = 5. Clients, rounds and sizes are not extra repetitions.
    When the sizes differ strongly, never report only their mean (owner, 24 December). "Strongly" means at least 20 points between the best and the worst size of a run. Do not average Small, Medium and Large over the seeds when the worst size changes: show the best and the worst size of each run.
    Compare like with like: the same number of methods and shares on both sides. For HS (FedAvg) the partner in HSM is ClusterFedAvg.
3. Report the mean, the 95 % t interval and all five seeds. Say "more" or "less" only if all five agree in sign and the interval excludes zero. Otherwise write "no clear direction". Never write "no effect" for that.
4. Label every result **registered main**, **registered secondary** or **exploratory**. Never move a result up.
5. HM against HOM carries H1. HSM against HS is secondary.
6. FedRolex stays in the averages, which are only an overview. Conclusions are drawn per method (owner, 24 December). Its clean score is already low, so small damage is not robustness. Show the clean score, the damage and the score under attack together.
    Where the text says that DC-FL lost less in HSM, the next sentence says: "FedDF did not lose less, but on 5G-NIDD it often kept a higher macro-F1, in line with its higher clean macro-F1." In HM it gives the FedDF result.
    Always name the score: macro-F1 or attacks detected. Never give attacks detected without false alarms (100 - recall of Benign or normal in `ids-classes.csv`).
7. A collapsed run is an outcome. Give the number of collapses beside every average that leaves them out, and do not state an interval from fewer than five seeds.
8. An unstable clean model stays in. Also give the result without that seed.
9. Do not compare the size of attacks that use different measures.
10. Do not claim a cause from a pattern. Say what would test it.
11. Use development data only. The reserved test set stays closed until the supervisor agrees to open it once.
12. Never change a measure, window or rule because of a result. If a question cannot be answered with our data, say so and stop.
13. No new training runs before the draft. Add no run to any plan: we decide only after all findings, images included (owner, 24 December). Later runs only from `docs/results/SUPPLEMENTARY_RUNS.md`, after approval, with the prediction written first.

## Questions

### A. Can we trust the numbers?
- A1. Is every planned run present once, or recorded as collapsed? *Done for IDS. Images waiting.*
- A2. Does a second, independent computation give the same numbers? *Done for IDS.*
- A3. Do conclusions depend on one seed? Leave each seed out in turn, for every clear result. *Done, section 4c.*
- A4. Do they depend on rounds 65-96? Repeat with rounds 33-64 and 89-96, as a check only. *Done, section 4d.*
- A5. How many comparisons were made, and how many clear results could be luck? State the total and the limits of five seeds. *Done, section 13b.*

### B. What does heterogeneity cost without attack?
- B1. Clean macro-F1 per condition, method, size and class. *Partly: classes open.*
- B2. Which clean models are weak or unstable, and does a weak start explain a small damage? Show damage against clean score. *Done, section 3b.*

### C. What does heterogeneity do to poisoning? (the core)
- C1. Data heterogeneity: HS minus HOM. *Done.*
- C2. Model sizes: HM minus HOM (H1). *Done.*
- C3. Model sizes with non-IID data: HSM minus HS. *Done.*
- C4. **Do the two add up or strengthen each other?** (HSM - HS) - (HM - HOM). *Done, section 4b.*
- C5. How do results change from 10 to 20 to 30 % attackers? Is there a jump, and does heterogeneity bring it earlier? *Done, section 4b.*
- C6. Which part comes from separating clients by size, and which from sharing parts between sizes? *Done, section 5b.*

### D. Which attack, and how?
- D1. Which attacks work in which condition, and which do nothing? *Done.*
- D2. Stealth: which attacks hide traffic while macro-F1 barely moves, and which raise false alarms? *Done, section 4f.*
- D3. Does the boost add damage over the plain flip? *Done.*
- D4. How far does success follow the attackers' share of the source class? *Done for the boosted flip. Plain flips open.*

### E. Which method? (H2)
- E1. FedDF and DC-FL minus ClusterFedAvg. *Done in HM and HSM, section 9 and `REGISTERED_H1_H2.md`. DC-FL is our own method.*
- E2. Why does server training help on one dataset and hurt on the other? *Done for classes; class counts of 5G-NIDD open.*
- E3. DC-FL with and without validation. *Done, section 9.* Do not write "validation protects DC-FL" or "DC-FL is better without validation": one ablation at 30 %, IDS only, our own method.
- E4. Which method gives the best balance of clean score and damage? Show both axes. Name no "robust" method. *Done, section 3c.*

### F. Who pays?
- F1. Small, Medium or Large? *Done.*
- F2. Which honest clients? Mean, spread and three worst. *Done for sign flip. Other attacks partly.*
- F3. Is a client hurt because of its size or because of its data? *Done, section 6b. In HSM on 5G-NIDD it cannot be answered with our data.*
- F4. Which classes are lost, and are they the rare ones? *Done, section 7b and `F4_CLASSES.md`.*

### G. When?
- G1. How fast does damage appear, by condition? *Done, section 4e.*
- G2. How much remains after the attack stops, and does heterogeneity slow recovery? *Done, section 11.*

### H. When does training break?
- H1. Where and how often. *Done.*
- H2. Which size first, and does it spread between sizes? *Done.*
- H3. Is class ownership inside a size group behind it? Test the image prediction as written. *Waiting.*
- H4. Low and high bounds for averages that miss collapsed runs. *Partly: 5 of 12 runs from `ids-rounds.csv`. HeteroFL and FedRolex need a lab PC.*

### I. Does it hold beyond IDS?
- I1. Repeat C to H on images with the same rules. *Waiting.*
- I2. Which findings hold on all four datasets, on one domain, or on one dataset only? One table. *Waiting.*
- I3. Attackers all in Large or all in Small (images). *Waiting.*

### J. What does it mean?
- J1. Compare each main finding with published work: agrees, disagrees or new. Read the paper before citing it. *Open.*
- J2. Link to the five effects of our survey: feasibility, stealth, persistence, impact, detectability. *Done; detectability cannot be answered without a defence.*
- J3. Practical advice that follows directly from a clear result. *Open.*
- J4. Limits: one architecture family, 30 clients, equal attackers per size, one non-IID level, no defence, five seeds, trusted server data, local epochs that differ between datasets. *Open.*

## For every question give
1. The answer in one sentence.
2. The numbers, with interval and five seeds.
3. Its label (rule 4).
4. What speaks against it, or another explanation.
5. A sentence that is safe for the paper, and one we must not write.
6. Where it goes: main text, appendix or nowhere.
7. The tool and file, so it can be repeated.

## Finish with
- A claims table: claim, evidence, label, datasets, strength (strong, moderate, weak).
- The three to five claims that carry the paper, and the figure for each.
- Results that disagree with our expectations.
- Questions our data cannot answer.
- Update `docs/results/FINDINGS.md` after every block, and check each number against the data before saving.

All questions that the IDS data can answer now are done. The owner chose five provisional main messages (`docs/results/CANDIDATE_CLAIMS.md`, `docs/results/IDS_SUMMARY.md`). They are confirmed or changed with the images. Write no final claims table before that. Next: the image questions when their runs finish. Stop after each block and discuss it with me.

---

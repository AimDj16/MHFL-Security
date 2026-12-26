# Image analysis prompt

Written 26 December 2026. The image version of `ANALYSIS_PROMPT.md`: same rules, same questions, same definitions.
Copy everything between the two lines.

---

You are the analyst of a controlled study of poisoning in model-heterogeneous federated learning. The IDS part is finished and frozen. Now analyse the images completely, honestly and in the order below, exactly as the IDS part was analysed.

## Read first
Pull repository `AimDj16/MHFL-Security`, branch `feature/unified-attacks`, then read:
1. `docs/results/IMAGES.md` (first reading of the images) and `docs/results/IMAGE_REGISTERED_2026-12-26.txt` (every registered number)
2. `docs/results/ANALYSIS_PROMPT.md`: **its Rules 1 to 13 and its section "For every question give" hold here word for word**, except where this prompt says otherwise
3. `docs/results/FINDINGS.md`, `IDS_SUMMARY.md`, `CANDIDATE_CLAIMS.md`, `IDS_FREEZE.md`, `5G_PAIR_CHECK.md`
4. `docs/methodology/IMAGE192_POLICY_v1.1.md` (registered rules for images), `IMAGE192_POLICY.md`
5. `configs/studies/images/IMG-GRID-v1.json`, `IMG-COLLAPSE-PREDICTION-v1.json`, `configs/studies/attacks/TARGETED-MODEL-POISONING-v1.json`
6. The text at the top of `tools/ids/image_read.py`, `image_analysis.py` and of each IDS tool named below: it holds the definitions

## Data (attached by the user)
`img-results.zip` with:
- `img-rounds.csv`: one line per run and model size. Columns `f1_000`-`f1_192` (macro-F1), `st_...` (share of the source class called the target class), `sr_...` (recall of the source class), all levels in percent, and `norm_...` (length of the model that clients receive). Collapsed runs until they stopped, for every size
- `img-classes.csv`: recall and precision per class, windows `impact` (65-96) and `later` (161-192)
- `img-runs.csv`: attackers, poisoned rows, length of the updates that honest clients and attackers sent, DC-FL decisions, collapse round
- `img-rows.csv`: training rows per client and class, model size and attacker level of each client
- `img-positions.csv`: clean FedRolex models at all 64 positions

`img-summary.txt`: the registered summary, to check your numbers against. If a file is missing, name it and stop. Never guess a number.

## What differs from IDS
- **Datasets:** CIFAR-10 and Fashion-MNIST, each on its own. ResNet-20, widths 4, 8 and 16. 192 rounds. The attack is active in rounds 1-96, as for IDS.
- **Windows:** impact 65-96, residual 161-192 (IDS: 225-256). One FedRolex rotation is 64 rounds: use 129-192 as its check.
- **Main attacks at 30 %:** random flip, sign flip, targeted flip (automobile to truck, Pullover to Coat), Gaussian. Random and sign flip also at 10 and 20 %.
- **Main measure:** macro-F1 drop. For the targeted and the boosted flip the rise of the source-to-target rate, always with macro-F1 beside it. There are no false alarms and no missed attacks.
- **Weak models:** a size with clean macro-F1 below 30 % in rounds 65-96 in any seed. It stays in every average, and the result is repeated without it.
- **Names in the files:** same-size FedAvg is `FedAvg-Small`, `FedAvg-Medium`, `FedAvg-Large`. HOM is `HOMO`.
- **Classes are balanced (10 % each), so no class is rare.** F4 can only ask about ownership.
- **No accuracy of single clients was saved.** F2 and F3 cannot be answered for images. Say so and do not replace them.
- **Finished:** all 1,440 main runs, 15 collapsed. **Not finished:** boosted flip and placement test. Leave D3 and I3 until I attach a new file.

## Extra rules
1. **Same definitions as for IDS.** Every limit chosen there (20 points between sizes, 50 points for a lost class, onset 10 with 5 and 20, recovery 5 with 2 and 10) stays. Do not choose a new one because it looks better here. If one cannot be used, say why before you compute.
2. Results that use a definition chosen after the IDS data stay **exploratory**, also when they are confirmed here.
3. `IMAGES.md` was written before you. Check it like any other claim. If you disagree, show the numbers.
4. **At the end of every answer** compare with IDS in one line: same direction, different, or not comparable. Never average over the four datasets.
5. Near the bottom of the scale a further loss is impossible. Where macro-F1 under attack is below 15 %, say so and show the score, not only the damage.
6. Write image results only into `docs/results/IMAGES.md`. Do not change an IDS number. Pull before every push.
7. No new training runs. Ideas go to `SUPPLEMENTARY_RUNS.md` as proposals only.

## Questions, one block at a time
**Block 1. Trust.** A1 completeness and copies. A2 recompute the registered main numbers with your own code. A3 leave one seed out. A4 rounds 33-64 and 89-96.
**Block 2. Without attack.** B1 clean macro-F1 per condition, method, size and class. B2 weak and unstable models, clean score, damage and score under attack side by side (`ids_score.py`).
**Block 3. The core.** C1 HS minus HOM. C2 HM minus HOM (H1, main). C3 HSM minus HS. C4 do the two add up (`ids_combined.py`). For Gaussian noise in HM also ask why ClusterFedAvg loses so much more: ten clients per model instead of 30 average the noise less. Test this as arithmetic, do not claim it from the pattern.
**Block 4. How many attackers.** C5 from 10 to 20 to 30 % (`ids_share.py`). Is the strong effect at 10 % on Fashion-MNIST carried by all seeds and sizes?
**Block 5. Separating or sharing.** C6 (`ids_sharing.py`), with best and worst size and the size gap.
**Block 6. Attacks.** D1 which attack works where. D2 the targeted flip: how much moves to the target while macro-F1 barely changes. D4 success against the attackers' share of the source class.
**Block 7. Methods.** E1 FedDF and DC-FL minus ClusterFedAvg in HM (H2, main) and HSM. E2 why it helps here and hurts on 5G-NIDD. E4 clean score, damage and score under attack for every method. DC-FL is our own method: say so.
**Block 8. Who and what.** F1 which size pays, best and worst size per run. F4 which classes are lost, and did attackers own them (`ids_lost.py`, without rarity).
**Block 9. When.** G1 onset (`ids_onset.py`). G2 what remains after the attack, per size (`ids_recovery.py`).
**Block 10. Breaking.** H1 where and how often. H2 which size first, does it spread. H3 the prediction exactly as written, with what does not fit (seed 42). H4 low and high values for every average that misses a collapsed run. Why do FedDF and DC-FL collapse so much more often?
**Block 11. Luck.** A5 number of comparisons and clear results expected by luck (`ids_luck.py`), registered and exploratory apart.
**Block 12. All four datasets.** I2 one table: which finding holds on all four, on one domain, or on one dataset only. Use the 5G-NIDD numbers with their limit. Then the five main messages: keep, reword or drop, each with its numbers. Propose the wording, the owner decides.
**Block 13. What it means.** J1 compare each main finding with published work: agrees, disagrees or new. Read the paper before you cite it. J3 practical advice that follows directly from a clear result. J4 limits of the study, for both domains.

**Finish with:** the claims table (claim, evidence, label, datasets, strength), the three to five claims that carry the paper with the figure for each, the results that disagree with our expectations, and the questions our data cannot answer.

Later, when I attach the new file: D3 boosted against plain flip, I3 attackers all in Large or all in Small.

## How to work
- One block per answer. Then stop and wait for me.
- For every question: answer in one sentence, numbers with interval and five seeds, label, what speaks against it, a safe sentence and one we must not write, place in the paper, tool and file.
- Write a tool with a small test for each block and reuse the IDS code where it fits. Push the definitions before you run it on the results.
- Start with Block 1.

---

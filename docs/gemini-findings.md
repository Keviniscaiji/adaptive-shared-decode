# Gemini 4 Argon High review findings

Verbatim review body except for temporary link targets. Numerical claims in this review are assessed in [the response](gemini-review.md).

### Overview Assessment (Brief Referee Summary)
The manuscript studies two practical host-side control decisions in multi-consumer video decoding: (1) how long to delay dispatching a decoder to batch closely spaced requests, and (2) which decoded frames (`earliest` vs. `recent`) to retain in a bounded memory pool for a lagging consumer. While the sequential fallback identity $D = (F+1) + (m+1)$ (input.txt (review input L51-L55)) is clean and useful for forward-only single-GOP streams, cross-checking the manuscript claims against the two experiment scripts reveals six substantive validity and interpretation issues that require revision before publication.

---

### Finding 1 — Cost-Model Mismatch & Incomplete Reporting in the 1080p RGB Replication (Validity & Interpretation)

- **Exact Citations**:
  - Manuscript Abstract (input.txt (review input L18)), Section 4 (input.txt (review input L51-L57)), Section 5.2 (input.txt (review input L103)), Section 5.4 & Table 2 (input.txt (review input L147-L164)).
  - Script 1: `static_rule` (review input L236-L237), `Reader.read` (review input L252-L266), and `trial` (review input L269-L309).
- **Validity & Interpretation Issue**:
  1. **Unmodeled per-miss RGB conversion cost reverses CPU optimality at 1080p ($G=48, L=6$)**:
     In `Reader.read` (review input L258-L265), advancing across intermediate frames in `self.iterator` only increments `self.outputs += 1` without converting pixels; `frame.to_ndarray(format='rgb24')` is invoked **only when `self.position == target`** (i.e., once per cache miss):
     ```python
     for frame in self.iterator:
         self.position += 1
         self.outputs += 1
         if self.position == target:
             start = time.process_time()
             result = frame.to_ndarray(format='rgb24')
             self.convert_cpu += time.process_time() - start
             return frame.pts, result
     ```
     Consequently, true follower CPU work is a two-term function $\text{Cost} = c_{\text{dec}} \cdot D_{\text{outputs}} + c_{\text{conv}} \cdot |M|$ (plus pool insertion/eviction overhead), where $|M| = \text{SAMPLES} - \text{hits}$ is the miss count. At $G=48, L=6, \text{CAP}=2$, `recent` (selected by both `static` and `selector`) reduces total iterator outputs $D$ from $270$ (`earliest`) to $262$ (saving $8$ non-converted decode steps), but reduces cache hits from $4$ to $2$—incurring **two extra $1920\times 1080$ `rgb24` conversions** ($\approx 4.3\text{ ms}$ out of `RGB ms = 152.0`) and $36$ dict insertions / $34$ evictions (input.txt (review input L289-L293)) versus only $4$ insertions for `earliest`. As a result, `static`/`recent` consumes **1.7% more CPU than `earliest`** (Table 2 row 4: `Earliest = 1.017`, input.txt (review input L159); and `1.000` tie at $L=2$, input.txt (review input L158)). Thus, at 1080p RGB, optimizing emitted iterator frames $D$ alone selects the **CPU-inferior** policy at $G=48$.
  2. **Table 2 omits `Recent`, inverts the CPU ratio definition, and compares `Earliest` against itself at $G=8$**:
     Every earlier table and figure (Figure 2, input.txt (review input L89); Table 1, input.txt (review input L113-L125); Figure 4, input.txt (review input L137)) defines CPU ratio as $\text{CPU}_{\text{policy}} / \text{CPU}_{\text{baseline}}$ ($<1$ favors the policy). Table 2 (input.txt (review input L150)) flips this to $\text{CPU}_{\text{static}} / \text{CPU}_{\text{policy}}$ and **omits the `Recent` column** even though five policies were timed (input.txt (review input L147), input.txt (review input L332-L333)). Because `static_rule(8, lag, 4)` (review input L236-L237) evaluates $8 > 4L$ (`False` for both $L=2$ and $L=6$), `Static`, `Earliest`, and `Selector` all execute `'earliest'` in Rows 1–2 of Table 2 (input.txt (review input L156-L157)). The `Earliest` (`1.002`, `1.000`) and `Selector` (`0.997`, `0.989`) columns at $G=8$ merely compare separate repetitions of `'earliest'` against itself, while `'recent'`'s 1080p frame count and CPU time at $G=8$ are never shown.
- **Actionable Recommendation**:
  1. Add the missing `Recent` column (and its emitted frame counts) to Table 2 and normalize all Table 2 CPU ratios to $\text{CPU}_{\text{policy}} / \text{CPU}_{\text{independent}}$ for consistency with Table 1 and Figures 2 and 4.
  2. Generalize the replay cost model and selector objective from pure iterator output count $D$ to a weighted cost $c_{\text{dec}} D + c_{\text{conv}} |M|$, and revise Section 5.4 (input.txt (review input L164)) to explain that when per-hit pixel conversion is costly relative to single-frame decode, sacrificing hits to save a few trailing iterator outputs can hurt net CPU time.

---

### Finding 2 — Correctness Hashing Inside Timed Regions Compresses CPU Ratios (Validity & Interpretation)

- **Exact Citations**:
  - Manuscript Section 3.2 (input.txt (review input L45-L48)), Section 5.3 (input.txt (review input L133)), Section 5.4 (input.txt (review input L147), input.txt (review input L164)).
  - Script 1: `trial` (review input L270-L308).
- **Validity & Interpretation Issue**:
  In `trial` (review input L270-L308), `start = time.process_time()` wraps the entire execution loop including two full-frame cryptographic SHA-256 digests (`hashlib.sha256(item[1]).hexdigest()`) per sampled position (input.txt (review input L287) and input.txt (review input L303)):
  ```python
  item = producer.read(tick * STRIDE)
  assert (item[0], hashlib.sha256(item[1]).hexdigest()) == reference[tick]
  ...
  assert (item[0], hashlib.sha256(item[1]).hexdigest()) == reference[index]
  ```
  Each 1080p `rgb24` frame is $1920 \times 1080 \times 3 = 6{,}220{,}800\text{ bytes}$, so every trial hashes $72 \times 6.22\text{ MB} = 447.9\text{ MB}$ inside the timed CPU region (even re-hashing the identical cached NumPy array on every follower hit). Similarly, in the grayscale retention and next-use experiments (input.txt (review input L44-L48), input.txt (review input L133)), the actual visual descriptors operate on a subsampled $8\times 8$ grid ($1/64$ of the pixels), while full-buffer SHA-256 verification is included in whole-process CPU time (`"CPU is whole-process time including conversion, both tasks and correctness hashing"`, input.txt (review input L48)).
  Adding a large policy-invariant verification cost $C_{\text{hash}}$ to both numerator and denominator biases every reported ratio $(\text{CPU}_{\text{decode}} + C_{\text{hash}}) / (\text{CPU}_{\text{indep}} + C_{\text{hash}})$ toward $1.0$. In Section 5.4 (input.txt (review input L164)), the manuscript attributes this attenuated ratio to workload physics (*"The RGB and digest costs of a served frame limit the effect of reducing iterator outputs"*), conflating benchmark-harness verification (`hashlib.sha256`) with genuine media-supply overhead.
- **Actionable Recommendation**:
  Exclude verification hashing from timed CPU measurements (e.g., accumulate digest time and subtract it from `cpu`, or verify outputs after stopping the timer, just as `convert_cpu` and `planning_cpu` are isolated in input.txt (review input L262-L264) and input.txt (review input L278)), and report uncontaminated CPU ratios across Tables 1–2 and Figures 2 and 4.

---

### Finding 3 — Same-Tick Event Ordering ("Production Precedes Consumption") Creates an Artificial Off-by-One Failure for `recent` When $\text{CAP} = L$ (Validity & Interpretation)

- **Exact Citations**:
  - Manuscript Section 3.2 (input.txt (review input L46)), Section 5.1 (input.txt (review input L92)), Section 5.4 (input.txt (review input L145)), Table 2 (input.txt (review input L156-L158)).
  - Script 1: `trial` (review input L284-L303).
- **Validity & Interpretation Issue**:
  In `trial` (review input L284-L303) (and Manuscript input.txt (review input L46): *"Production precedes consumption on a tick"*), at every `tick`, the producer reads `tick * STRIDE` and performs pool eviction/insertion **before** the follower consumes `index = tick - lag` on the exact same tick:
  ```python
  if len(pool) == CAP and rule == 'recent':
      del pool[min(pool)]
  if len(pool) < CAP:
      pool[tick] = item
  ...
  index = tick - lag
  if index >= 0:
      if index in pool:
          item = pool.pop(index)
  ```
  Consider what happens whenever pool capacity equals follower lag ($\text{CAP} = L$, such as $L=2, \text{CAP}=2$ in Table 2 rows 1 & 3, and in the grid evaluation of Section 5.4 at $L=2, \text{CAP}=2$ and $L=4, \text{CAP}=4$):
  - At `tick = 2`, frame `0` is due to be consumed by the follower on **this exact tick** (`index = 2 - 2 = 0`).
  - Because producer admission runs first while `pool` holds `{0, 1}`, `recent` executes `del pool[min(pool)]` (input.txt (review input L290)) and **evicts frame `0` immediately before line 297 checks `if 0 in pool`**.
  - This repeats on every subsequent tick (`tick = 2, 3, ..., 35`), causing `recent` to evict the exact frame demanded on the current tick and suffer **34 consecutive misses out of 36 requests** (emitting $262$ frames at $G=48, L=2$ in Table 2, input.txt (review input L158)).
  - Meanwhile, `earliest` refuses to admit frame `2` on line 291, allowing line 297 to immediately pop frame `0` and free the slot for `tick = 3`, achieving 24 hits out of 36.
  - Notably, the specific failure highlighted in Section 5.4 (input.txt (review input L145): *"A failure occurs at $G=32, L=2, S=8$, and two slots. Recent retention emits 434 frames and earliest emits 378"*) is entirely driven by this same-tick eviction ordering at $L = \text{CAP} = 2$. If ready follower consumptions at `tick` are drained before admitting the new producer frame (or if eviction does not drop a frame with an active request on the current tick), a pool of size $\text{CAP} = L$ achieves a **100% hit rate under both policies** (emitting $135$ frames instead of $262$ at $G=48, L=2$ and eliminating the $G=32, L=2, \text{CAP}=2$ failure).
- **Actionable Recommendation**:
  Either execute due follower consumptions (`index = tick - lag`) prior to producer pool admission on the same tick, or prevent eviction of a frame already scheduled for consumption on that tick; if the current ordering is retained to model an in-flight producer buffer slot, adjust the static heuristic from $L \cdot S$ to $(L+1) \cdot S$ or compare against capacity $C$ explicitly.

---

### Finding 4 — Tautological "Next-Use" Oracle Comparison and Single-GOP Prefix Artifact at $G=48$ (Validity & Interpretation)

- **Exact Citations**:
  - Manuscript Abstract (input.txt (review input L18)), Section 2 (input.txt (review input L34)), Section 5.3 & Figure 4 (input.txt (review input L130-L141)).
- **Validity & Interpretation Issue**:
  1. **Mathematical tautology reported as an empirical gain in the Abstract**:
     In a single-follower ordered stream, Vidformer's next-use criterion specializes identically to `earliest` (input.txt (review input L131)). The two-rule `selector` simulates both `recent` and `earliest` (`next-use`) using the exact deterministic GOP-prefix formula and chooses $\min(D_{\text{recent}}, D_{\text{next-use}})$ (input.txt (review input L131)). Consequently, $D_{\text{selector}} \le D_{\text{next-use}}$ is a mathematical identity rather than an empirical finding. While Section 5.3 acknowledges this caveat late in the text (input.txt (review input L141): *"Non-increasing output counts follow from including next use among the candidates and predicting the model exactly; they are not independent evidence of scheduler superiority"*), the Abstract (input.txt (review input L18)) presents *"reduces emitted frames relative to next-use eviction in all twelve long-GOP conditions (median 9.0%), but none of twelve all-intra conditions"* as a primary experimental result.
  2. **The $G=48$ condition is tested on a 48-frame prefix containing only a single GOP**:
     Section 5.3 draws 12 positions from **only the first 48 frames** of each clip (input.txt (review input L133)). At keyframe interval $G=48$, a 48-frame prefix (frames $0 \dots 47$) contains **only one keyframe at frame 0**—reducing the stream to a single unindexed GOP where Equation (1) ($D = (F+1)+(m+1)$, input.txt (review input L52-L54)) holds and `recent` trivially dominates `earliest` on every trace by caching the final ticks (input.txt (review input L141): *"At interval 48, recent retention alone matches the selector throughout"*).
  3. **No net CPU benefit in the only multi-GOP predictive regime ($G=8$)**:
     At $G=8$ (the only setting with multiple multi-frame GOPs where neither fixed policy dominates universally), the selector's median frame reduction over `next-use` is **0%** ($682$ vs. $689$ total frames across 12 conditions) and its median CPU ratio is **1.005** (slower than `next-use` alone, input.txt (review input L141)).
- **Actionable Recommendation**:
  1. Revise the Abstract (input.txt (review input L18)) to clarify that at $G=48$ the 9.0% reduction is achieved by fixed `recent` retention over `earliest`/`next-use` on a single-GOP prefix, whereas dynamic trace selection provides 0% median frame reduction (and no CPU gain) at $G=8$.
  2. Extend the trace prefix length in Section 5.3 to span multiple GOPs at $G=48$ (e.g., $\ge 144$ frames as in Section 5.4, input.txt (review input L147)) so that inter-GOP seeking is actually exercised in the long-GOP condition.

---

### Finding 5 — Confounded Evaluation of the Static Rule $G > LS$ Across Irregular and Regular Traces (Validity & Interpretation)

- **Exact Citations**:
  - Manuscript Abstract (input.txt (review input L18)), Section 5.4 (input.txt (review input L143-L146)).
  - Script 1: `static_rule` (review input L236-L237).
- **Validity & Interpretation Issue**:
  1. **The 727/768 irregular-trace test holds $L=5, S=4$ constant and never tests variation in $L$ or $S$**:
     In Section 5.4 (input.txt (review input L145)), the 768 conditions consist of $128\text{ seeds} \times 2\text{ pool sizes } (2,4) \times 3\text{ GOP intervals } (G \in \{1, 8, 48\})$, all evaluated with **fixed nominal values $L=5, S=4$** ($LS = 20$). Because $L$ and $S$ never vary across the 768 conditions and $G \in \{1, 8, 48\}$, the rule $G > 20$ degenerates to the fixed mapping $G \in \{1, 8\} \mapsto \text{earliest}$ and $G = 48 \mapsto \text{recent}$. Moreover, $512$ of the $768$ conditions ($66.7\%$) are the trivial boundary endpoints $G=1$ (all-intra, where `earliest` wins/ties in $256/256$ runs) and $G=48$ (single-GOP 48-frame prefix, where `recent` wins in $256/256$ runs). Thus, **any arbitrary threshold between $8$ and $47$ achieves the exact same $727/768$ ($94.7\%$) score**, providing no empirical validation of the product $L \cdot S$.
  2. **Uncontested zero-miss ties ($C \ge L+1$) inflate the 231/280 regular-grid accuracy**:
     On the 280-configuration regular grid ($7\text{ GOPs} \times 5\text{ lags} \times 4\text{ strides} \times 2\text{ budgets } \{2,4\}$, input.txt (review input L145)), whenever pool capacity $C \ge L + 1$ (all $L=1$ runs at $C \in \{2,4\}$ and all $L \in \{2,3\}$ runs at $C=4$—at least $112$ of $280$ configurations, or $40\%$), **neither policy ever overflows the pool**, so both emit $0$ follower frames and tie automatically regardless of the rule chosen.
  3. **Omission of pool capacity $C$ from `static_rule` (review input L236-L237)**:
     Whether a lagging consumer causes long intra-GOP replay depends on how far the producer advances *after the pool saturates* (which depends on $C$), yet `static_rule(gop, lag, step)` ignores $C$.
- **Actionable Recommendation**:
  Report accuracy of the static rule restricted to **contested overflow conditions** (where $D_{\text{recent}} \ne D_{\text{earliest}}$), vary the irregular generator's lag $L$ and stride $S$ distributions across conditions (along with intermediate multi-GOP intervals $G \in \{16, 24, 32\}$), and test whether incorporating pool capacity $C$ into the threshold improves discrimination on intermediate GOPs.

---

### Finding 6 — Dispatch Slack-Capped Rule (`adaptive`) Consumes 100% of Urgent Slack Using an Uncontended Median Estimate (Validity & Interpretation)

- **Exact Citations**:
  - Manuscript Section 3.1 (input.txt (review input L39-L41)), Section 5 (input.txt (review input L65-L67)).
  - Script 2: `CASES` (review input L367-L369), `trial` (review input L372-L411), and `main` (review input L425-L438).
- **Validity & Interpretation Issue**:
  1. **Deterministic deadline miss by design of `cutoff()` and `urgent_then_late`**:
     In `main` (review input L425-L430), the service estimate `est` ($\hat{s}$) is the **median** of 5 isolated, single-consumer warm runs (`run_decoder(path, {'0': targets['0']}, W, H)`). In `urgent_then_late` (`releases = [0, 0.040, 0.050]`, input.txt (review input L368)), Request 0 is given deadline $d_0 = \hat{s} + 0.015\text{ s}$ (input.txt (review input L436)). Under `adaptive`, `cutoff()` (review input L388-L393) computes:
     ```python
     limit = min(limit, *(releases[i]+slos[i]-estimate for i in pending))
     ```
     For Request 0 at $t=0$, `limit` equals $0 + (\hat{s} + 0.015) - \hat{s} = 0.015\text{ s}$. Because Request 1 does not arrive until $t = 0.040\text{ s}$, the harness sleeps until $t = 0.015\text{ s}$ (input.txt (review input L397-L399)) and dispatches Request 0 **alone** with **zero remaining slack** ($d_0 - 0.015 = \hat{s}$), and then dispatches group `{1, 2}` concurrently on a separate worker thread while Request 0 is still running (input.txt (review input L404-L406)). Because $\hat{s}$ is a solo-run *median* (exceeded 50% of the time even without contention) and omits `time.sleep` wakeup overshoot (input.txt (review input L398)), thread dispatch delay (input.txt (review input L387)), multi-consumer frame hashing overhead when grouped, and CPU contention from the overlapping `{1, 2}` FFmpeg process, waiting the full $d_0 - \hat{s}$ guarantees deadline misses (7/7 misses). While Section 5 notes that *"Using a median service estimate leaves little margin for contention and scheduling variability"* (input.txt (review input L67)), no conservative or contention-aware calibration (e.g., upper quantile + safety margin $\Delta$) is tested to show that slack-capped coalescing can actually preserve urgent deadlines while grouping when slack permits.
  2. **Inconsistency between full-clip scanning in Script 2 (`assert n == N`) and last-request termination in Section 4 ($F+1$)**:
     In `trial` (review input L383-L385), `assert n == N` ($N=120$) verifies that every FFmpeg process decodes and RGB-converts all 120 frames to the end of the clip even when a single consumer's final requested frame is 110, 111, or 112 (`set(range(i, 120, 10))`), whereas Section 4 (input.txt (review input L51-L55)) models readers as stopping at their last requested frame $F$.
- **Actionable Recommendation**:
  Evaluate `adaptive` with an upper-quantile service bound $\hat{s}_{p95}(|G|) + \Delta_{\text{dispatch}}$ that accounts for group size, concurrent decoder contention, and timer jitter (and test an arrival case where Request 1 arrives at e.g. $8\text{ ms} < 15\text{ ms}$ so grouping can actually occur before the urgent cutoff), and explicitly note why Script 2 forces full-clip decoding (`n == N`) rather than terminating at $\max(\text{targets})$.

---


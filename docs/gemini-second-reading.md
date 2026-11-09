Here is an independent multimedia systems review of the manuscript, organized into **four prioritized findings** with exact data citations from the text and code and actionable corrections.

---

### Finding 1 (Priority 1 — Critical): Synchronous Pre-Consumption Insertion Causes `recent` to Thrash ($0\%$ Steady-State Hit Rate) Whenever $C \le L$, Making Its $G=48$ Advantage and the Static Rule $G > LS$ an End-of-File Boundary Artifact

* **Evidence and Mechanism:**
  In `trial()` (and Section 3.2), producer insertion executes **before** follower consumption on the same tick:
  ```python
  if len(pool) == CAP and rule == 'recent':
      del pool[min(pool)]
  if len(pool) < CAP:
      pool[tick] = item
  ...
  index = tick - lag
  if index in pool:
      item = pool.pop(index)
  ```
  Because the new frame at `tick` is inserted before `index = tick - lag` is popped, holding the incoming frame alongside $L$ unconsumed frames requires capacity $C \ge L + 1$.
  * **When $C \ge L + 1$** (e.g., $C=2, L=1$ or $C=8, L=6$ in Figure 2; or $C=4, L=2$ in the Section 5.3 grid), the pool never overflows and both `recent` and `earliest` achieve a $100\%$ hit rate.
  * **When $C \le L$** (the only regime where policy choice matters, including $C=2, L=6$ in Sections 3.2/5.1 and both $C=2, L=2$ and $C=2, L=6$ in Section 5.3), every frame inserted under `recent` at tick $t \in [0, N - C - 1]$ becomes `min(pool)` and is **unconditionally evicted at tick $t + C \le t + L$ before the follower requests it at tick $t + L$**. Even at $C = L = 2$ (Table 2), `recent` evicts frame $t-2$ at the top of tick $t$ microseconds before the follower requests `index = t - 2` on the same tick.
  * Consequently, `recent` has a **$0\%$ hit rate during steady-state streaming** whenever $C \le L$. The only hits `recent` ever gets are the final $C = 2$ frames ($\{N-2, N-1\}$) that survive after `if tick < SAMPLES:` stops producer insertions at end-of-file (`hits = 2` in Figure 3, and `hits = 2` out of $36$ at both $L=2$ and $L=6$ in Table 2). Thus, `recent` can save at most $C \cdot S$ frames at the tail of the **single final GOP** of any clip.
  * By contrast, `earliest` operates as a periodic filter with period $L + 1$ ticks ($C$ hits followed by $L + 1 - C$ misses per period), yielding $\approx \frac{C}{L+1}N$ hits across the entire stream. `recent` beat `earliest` at $G = 48$ only because:
    1. Sections 3.2 and 5.1 tested **single-GOP prefixes** ($N = 45$ or $48$ frames, $12$ samples at stride $S = 4$), where `recent`'s 2 EOF hits truncated the only GOP in the clip from $90$ to $82$ frames while `earliest`'s period $L+1 = 7$ missed tick $11$ (frame $44$).
    2. Section 5.3 ($N = 144$, three 48-frame GOPs of $12$ samples each) tested $L = 2$, where period $L + 1 = 3$ evenly divides the $12$ samples per GOP ($12 = 4 \times 3$), aliasing the single miss per period ($j = 2$) onto the final sample of every GOP (ticks $11, 23, 35$).
  * When a clip spans multiple GOPs without this phase aliasing—as demonstrated by the manuscript's own failure case at $G = 32, L = 2, S = 8, C = 2$ ($36$ samples across $9$ GOPs of $4$ samples each)—`recent` misses all $32$ samples in the first $8$ GOPs and hits only the final $2$ samples at EOF ($225$ producer + $209$ follower = **$434$ emitted frames**), whereas `earliest`'s 3-tick cycle hits the final sample in $2$ of every $3$ GOPs, saving $72$ frames (**$378$ emitted frames**).

* **Actionable Corrections:**
  1. **Swap same-tick consumption and production (or adjust capacity accounting):** Execute follower consumption (`index = tick - lag`) before producer pool insertion on the same tick so that $C = L$ suffices for full hits, or explicitly prove in Section 4 that under pre-consumption insertion `recent` degenerates to 0% steady-state hits whenever $C \le L$.
  2. **Make the static rule capacity- and horizon-aware:** Replace $G > LS$ with a rule parameterized by capacity $C$ and number of GOPs $K$: for $C \ge L + 1$ (pre-consumption) both policies achieve $100\%$ hits; for $C \le L$, `recent` saves at most $C \cdot S$ frames in the final GOP alone, whereas `earliest` saves frames across all $K$ GOPs unless $\text{samples per GOP} \equiv 0 \pmod{L+1}$.
  3. **Extend clip prefixes beyond 1–3 GOPs:** Evaluate multi-GOP clips ($\ge 8\text{--}10$ GOPs) at $G = 48$ and non-divisible lags/strides so that end-of-file draining of the last $C$ slots does not dominate the result.

---

### Finding 2 (Priority 2 — Major): The Replay Cost Model Omits Per-Miss Format-Conversion Work (`to_ndarray(format='rgb24')`), While In-Loop SHA-256 Hashing Distorts 1080p CPU Ratios and Table 2 Omits `Recent`

* **Evidence and Mechanism:**
  * **Unmodeled per-miss conversion work:** Section 4 and `replay_outputs()` model follower fallback cost solely by decoded iterator frames $D = (F+1) + (m+1)$ (or $\sum_k (m_k - k + 1)$). However, in `Reader.read()`, color conversion (`frame.to_ndarray(format='rgb24')`) executes **only when `self.position == target`**—i.e., on the $36$ producer reads plus $|M| = 36 - \text{hits}$ follower misses, and **never** on intermediate decoded frames (`self.position < target`). Thus, follower CPU time is governed by two separate terms:
    $$\text{CPU}_{\text{follower}} \approx c_{\text{decode}} \cdot D_{\text{follower}}(M) + c_{\text{convert}} \cdot |M|$$
    At 1080p (Table 2), `RGB ms` is $109.4\text{--}152.2\text{ ms}$, dominating software decode time.
  * **Why `static` (`recent`) is slower than `earliest` at $G=48, L=6$ (`1.017`) and why $L=2$ and $L=6$ tie (`262` frames):** At $G = 48$, `static` and `selector` pick `recent`, which gets only **2 hits and 34 misses** ($36 + 34 = 70$ RGB conversions) at **both** $L = 2$ and $L = 6$—explaining why Rows 3 and 4 in Table 2 have the exact same emitted frames (`262`) and nearly identical RGB conversion CPU (`152.2 ms` vs. `152.0 ms`). By contrast, `earliest` gets **24 hits (12 misses, 48 RGB conversions, 270 frames)** at $L = 2$, and **11 hits (25 misses, 61 RGB conversions, 266 frames—since tick $35 = 5 \times 7 + 0$ is a hit!)** at $L = 6$. Selecting `recent` over `earliest` at $G = 48$ saves only $4\text{--}8$ decoded frames at the cost of **$9$ to $22$ additional 1080p YUV-to-RGB24 conversions**, which directly causes `static` to consume **$1.7\%$ more CPU than `earliest` (ratio `1.017`)** at $G = 48, L = 6$.
  * **Conflation of RGB conversion and SHA-256 hashing:** Section 5.3 states: *"The RGB and digest costs of a served frame limit the effect of reducing iterator outputs."* This conflates two opposite effects: RGB conversion is **avoided on cache hits** (paid $36 + |M|$ times), whereas `hashlib.sha256(item[1]).hexdigest()` is a correctness check executed inside `time.process_time()` on all $72$ deliveries ($72 \times 6{,}220{,}800\text{ B} = 447.9\text{ MB}$ hashed per trial), inflating the common denominator of all CPU ratios in Table 2 (`0.783`–`0.992`).
  * **Incomplete Table 2 and missing cross-references:** Section 5.3 states *"We time five policies (independent, earliest, recent, static and selector)"*, but Table 2 omits the `Recent` column entirely (hiding `recent`'s performance at $G = 8$ where `static` picks `earliest`). Furthermore, Table 2 and all five figures (Figures 1–5) lack `\label` and `\ref` citations in the LaTeX source.

* **Actionable Corrections:**
  1. **Incorporate per-miss conversion cost into the selector and accounting model:** Model follower work as $w_{\text{dec}} D_{\text{follower}}(M) + w_{\text{conv}} |M|$ (calibrated from `conversion_cpu`) so high-resolution retention decisions do not trade $22$ extra 1080p RGB conversions to save $8$ decoded frames.
  2. **Exclude SHA-256 verification from timed CPU intervals:** Move `hashlib.sha256(item[1]).hexdigest()` outside `time.process_time()` (or time and subtract `hash_cpu` separately, just as `convert_cpu` is tracked) across both the 1080p and grayscale harnesses.
  3. **Restore the `Recent` column in Table 2 and add LaTeX labels:** Add the `Recent` column to Table 2 and add `\label`/`\ref` tags to Table 2 and Figures 1–5.

---

### Finding 3 (Priority 3 — Major): The Dispatch Harness Waits for Window Expiration After All Consumers Have Arrived, and the Slack-Capped Rule Consumes $100\%$ of Slack Against a 50th-Percentile Single-Stream Estimate

* **Evidence and Mechanism:**
  * **Waiting after a complete group has arrived:** In the dispatch script (`trial()`), there are only $3$ consumers in the workload (`max_workers=3`, $3$ phases in `targets`). However, after the 3rd and final request (`i = 2`) arrives and is appended to `pending`, the post-loop block still sleeps until `cutoff()`:
    ```python
    if pending:
        time.sleep(max(0, origin+cutoff()-time.monotonic()))
        launch(pool)
    ```
    In `'burst'` (`releases = [0, 0.008, 0.016]`), all $3$ requests have arrived by $t = 16\text{ ms}$, yet `fixed30` sleeps an extra $14\text{ ms}$ (launching at $30\text{ ms}$, makespan `161.6 ms`, meaning actual grouped decode takes $161.6 - 30.0 = 131.6\text{ ms}$) and `fixed60`/`adaptive` sleep an extra **$44\text{ ms}$** (launching at $60\text{ ms}$, makespan `193.2 ms`). Dispatching immediately at $t = 16\text{ ms}$ once all $3$ consumers are present would yield a makespan of $\approx 16 + 131.6 = 147.6\text{ ms}$—beating `independent` (`156.1 ms`) in **both** completion time and CPU (`117.9 ms` vs. `375.2 ms`). Similarly, in `'separated'` (`releases = [0, 0.10, 0.20]`), sleeping $60\text{ ms}$ after the final request arrives at $200\text{ ms}$ inflates `fixed60`/`adaptive` makespan by an exact $+60.0\text{ ms}$ (`392.1 ms` vs. `332.1 ms`).
  * **Zero-margin P50 calibration under multi-process contention:** In `'urgent_then_late'` (`releases = [0, 0.040, 0.050]`, `slos = [est + 0.015, 1, 1]`), `est` ($\hat{s}$) is the **median** (50th percentile) of $5$ isolated, single-process warm runs. At $t = 0$, `adaptive` computes `cutoff() = min(0.060, d_0 - est) = 0.015` s and sleeps for the entire $15\text{ ms}$ slack. Request 0 then launches alone at $t = 15\text{ ms} + \delta_{\text{sleep}}$ with $<\hat{s}$ remaining time before deadline $\hat{s} + 15\text{ ms}$, and at $t = 100\text{ ms}$ (midway through Request 0's $\sim 140\text{--}156\text{ ms}$ decode) the harness launches a concurrent second FFmpeg process for group `[1, 2]`. Because $\hat{s}$ includes zero margin for (i) P50 service variance, (ii) OS `time.sleep` wakeup and thread/process launch overhead, and (iii) concurrent decode contention after $t = 100\text{ ms}$, `adaptive` misses the urgent deadline in **$7/7$ repetitions ($100\%$ miss rate)** versus **$0/7$** for `independent`.

* **Actionable Corrections:**
  1. **Trigger immediate dispatch on full batch capacity:** Launch the group immediately when `len(pending) == max_group_size` ($3$), or report both fixed-timer batching (unknown group size) and capacity-triggered batching (known consumer count).
  2. **Use a conservative service-time quantile plus launch/contention margin:** Replace $\hat{s} = \text{median}(\text{warm})$ in $\min_i(d_i - \hat{s})$ with an upper bound $\hat{s}_{\text{upper}} = \max(\text{warm}) + \delta_{\text{launch}} + \delta_{\text{contention}}$, and evaluate the miss rate across a sweep of slack margins ($15\text{--}45\text{ ms}$) rather than a single zero-margin point.

---

### Finding 4 (Priority 4 — Moderate): Both Candidate Admission Rules Ignore Intra-GOP Keyframe Distance ($x - k$), and Online Trace Selection (`Selected/2`) Degrades Median CPU Time Relative to the Chosen Static Policy

* **Evidence and Mechanism:**
  * **Why both rules miss the $G = 8$ optimum (`51` and `55` vs. `44` emitted frames):** In Section 5.1 ($G = 8, L = 6, C = 2$, $12$ samples $0, 4, \dots, 44$ across six 8-frame GOPs), even ticks ($2g$, frames $8g$) are **keyframes** with miss cost $1$ frame ($8g - 8g + 1 = 1$), whereas odd ticks ($2g+1$, frames $8g+4$) are **inter-frames** with miss cost $5$ frames ($8g + 4 - 8g + 1 = 5$). Because `earliest` ("next-use") and `recent` are blind to intra-GOP keyframe offset $x - k$, `Earliest/2` caches ticks $\{0, 1, 7, 8\}$. In GOP 4 (ticks $8$ and $9$, frames $32$ and $36$), `Earliest/2` retains **keyframe 32 (tick 8)** and bypasses **P-frame 36 (tick 9)**. When the follower misses P-frame 36 on tick 9, it must still seek to and decode keyframe 32 to reconstruct frame 36 ($36 - 32 + 1 = 5$ frames), yielding **zero saved decode work** from caching tick 8 (`Earliest/2` emits $30 + (0 + 5 + 5 + 1 + 5 + 5) = 51$ frames). A simple GOP-offset-aware rule that only admits non-keyframe P-frames ($x > k$, caching odd ticks $\{1, 3, 9, 11\}$ = frames $4, 12, 36, 44$) saves $4$ frames in each of $4$ GOPs, achieving the exact $2^{12}$-enumeration optimum of $60 - 16 = \mathbf{44}$ **frames** using the same $4$ hits.
  * **Net CPU penalty of online trace simulation (`Selected/2`):** In Table 1, charging the planner's simulation time causes `Selected/2` to have a strictly worse median CPU ratio than the underlying policy it selects in **every row**: `0.850` vs. `0.848` (`Earliest/2`) at $G = 1$, `0.908` vs. `0.899` (`Earliest/2`) at $G = 8$, and `0.943` vs. `0.941` (`Recent/2`) at $G = 48$. Likewise, in Section 5.2 (Figure 5), across $12$ irregular schedule/capacity conditions per GOP, the selector saves $0\%$ median frames at $G = 1$ and $G = 8$ (saving only $7$ frames total across all $12$ conditions at $G = 8$: `682` vs. `689` for `next-use` and `736` for `recent`) while worsening median CPU ratios to `1.006` ($G = 1$) and `1.005` ($G = 8$).

* **Actionable Corrections:**
  1. **Add a GOP-offset-aware admission policy:** Prioritize retaining frames with the largest intra-GOP replay distance $x - k$ (or bypass keyframes $x = k$ when $C \le L$), which directly closes the gap between `Earliest/2` (`51` frames) and the `44`-frame lower bound at $G = 8$ without trace enumeration.
  2. **Separate offline oracle bounds from online runtime selection:** Since the static branch costs $1.7\ \mu\text{s}$ versus $61.1\ \mu\text{s}$ for trace simulation and `Selected/2` never beats its chosen static constituent in median CPU in Table 1 or at $G \in \{1, 8\}$ in Figure 5, present trace simulation as an offline bound rather than an online per-clip runtime policy.

# Round 2: does less decoding also deliver results sooner?

Three arrival patterns are replayed on the same machine and the same synthetic 120-frame, 640×360 H.264 video. Each consumer requests a distinct set of 12 frames. Per-task frame counts and content digests are checked against independent runs. Each condition has seven repetitions, with randomized policy order within a repetition (seed 17). These are **105 scheduling trials and 315 task deliveries**, not 105 independent videos.

Each FFmpeg process uses one decoder thread; the independent policy can run three processes concurrently. Fixed windows are 15, 30, and 60 ms. The adaptive policy caps a 60-ms window using the estimated latest dispatch time for already arrived tasks. Its service estimate is the median of five warm-cache single-task observations; future requests are unknown. Results are delivered at group completion, without early streaming delivery. All tasks scan the entire video but sample different offsets: identical output-frame sets are not required for sharing.

Burst arrivals occur at 0/8/16 ms; urgent arrivals at 0/40/50 ms, with the first task's deadline set to the calibration value plus 15 ms; separated arrivals occur at 0/100/200 ms. Other deadlines are one second. Makespan includes arrival offsets and waiting. CPU is FFmpeg child-process user plus system time, excluding Python. Timing columns show medians of seven repetitions. Misses count all 21 deliveries per condition.

|Scenario|Policy|Makespan (ms)|FFmpeg CPU (ms)|Emitted frames|Deadline misses|
|---|---|---:|---:|---:|---:|
|burst|independent|156.1|375.2|360|0|
|burst|fixed15|165.3|239.3|240|0|
|burst|fixed30|161.6|117.9|120|0|
|burst|fixed60|193.2|118.4|120|0|
|burst|adaptive|195.6|119.4|120|0|
|urgent_then_late|independent|188.5|371.5|360|0|
|urgent_then_late|fixed15|188.4|241.4|240|7|
|urgent_then_late|fixed30|206.4|241.8|240|7|
|urgent_then_late|fixed60|191.6|118.7|120|7|
|urgent_then_late|adaptive|234.7|237.2|240|7|
|separated|independent|332.1|354.6|360|0|
|separated|fixed15|348.0|354.7|360|0|
|separated|fixed30|363.3|354.0|360|0|
|separated|fixed60|392.1|352.9|360|0|
|separated|adaptive|390.7|354.8|360|0|

**Interpretation.** The 30-ms burst window scans once and reduces CPU, but concurrent independent readers finish the batch sooner. In the urgent case, reserving only median single-task service time fails to protect the request: the adaptive rule misses its deadline in all seven repetitions. With separated arrivals, waiting provides no reuse and all three decodes still occur. These results do not justify a complex controller.

**Scope.** The file cache is warm; each group launches new FFmpeg processes. End-to-end timing includes RGB output, pipe transport, and hashing, whereas the child-CPU metric excludes Python work. Multiple CPU cores are available. Policies use the same per-process thread settings but consume different total core-seconds. There are no persistent workers, sparse seeks, real models, TPUs, or slow-consumer pixel pools in this experiment. One video and seven repetitions cannot estimate production tail latency. The result refutes the inference that reducing repeated decoding necessarily lowers completion time; it does not rule out sharing benefits under bounded memory and TPU input starvation.

[Raw trial records](../benchmarks/window-trials.json) · [Experiment script](../scripts/window_experiment.py) · [Submission criteria](journal.md)

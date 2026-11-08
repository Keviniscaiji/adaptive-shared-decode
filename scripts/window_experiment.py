"""Compare immediate parallel decode, fixed coalescing, and slack-capped coalescing.
All requested frames come from one immutable video in each trial.
"""
import hashlib
import json
import platform
import resource
import random
import statistics
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from benchmark_decode import run_decoder

W, H, N = 640, 360, 120
WINDOW = 0.060
MODES = ('independent', 'fixed15', 'fixed30', 'fixed60', 'adaptive')
CASES = {'burst': ([0, 0.008, 0.016], [1]*3),
         'urgent_then_late': ([0, 0.040, 0.050], [None, 1, 1]),
         'separated': ([0, 0.10, 0.20], [1]*3)}


def trial(path, releases, slos, mode, estimate, reference):
    def child_cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime
    cpu0 = child_cpu()
    origin = time.monotonic()
    pending, jobs = [], []
    def launch(pool):
        group = pending[:]
        pending.clear()
        def work():
            n, out = run_decoder(path, {str(i): set(range(i, N, 10)) for i in group}, W, H)
            end = time.monotonic() - origin
            assert n == N and all(out[k] == reference[k] for k in out)
            return group, end, n
        jobs.append(pool.submit(work))
    def cutoff():
        interval = int(mode[5:]) / 1000 if mode.startswith('fixed') else WINDOW
        limit = releases[pending[0]] + interval
        if mode in ('adaptive', 'guarded'):
            service = estimate[len(pending)] if mode == 'guarded' else estimate
            limit = min(limit, *(releases[i]+slos[i]-service for i in pending))
        return limit
    with ThreadPoolExecutor(max_workers=3) as pool:
        # Arrival trace drives the harness. Decisions see only admitted requests.
        for i, arrival in enumerate(releases):
            if pending and cutoff() <= arrival:
                time.sleep(max(0, origin+cutoff()-time.monotonic()))
                launch(pool)
            time.sleep(max(0, origin+arrival-time.monotonic()))
            pending.append(i)
            if mode == 'independent' or cutoff() <= time.monotonic()-origin:
                launch(pool)
        if pending:
            time.sleep(max(0, origin+cutoff()-time.monotonic()))
            launch(pool)
        done = [j.result() for j in jobs]
    latency = {i: end-releases[i] for ids, end, _ in done for i in ids}
    return dict(decoder_cpu_s=child_cpu()-cpu0, groups=[ids for ids, _, _ in done], seconds=max(x[1] for x in done),
                latency_s=latency, misses=sum(v > slos[i] for i,v in latency.items()),
                decoded_frames=sum(x[2] for x in done))


def main():
    rng = random.Random(17)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'clip.mp4'
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',
                        f'testsrc2=size={W}x{H}:rate=30','-frames:v',str(N),
                        '-c:v','libx264','-threads','1','-g','30','-bf','2',str(path)],check=True)
        targets = {str(i):set(range(i,N,10)) for i in range(3)}
        _, ref = run_decoder(path,targets,W,H)
        assert all(v['frames']==12 for v in ref.values())
        warm = []
        for _ in range(5):
            start = time.monotonic()
            run_decoder(path,{'0':targets['0']},W,H)
            warm.append(time.monotonic()-start)
        est = statistics.median(warm)
        for rep in range(7):
            jobs = [(k,m) for k in CASES for m in MODES]
            rng.shuffle(jobs)
            for case, mode in jobs:
                arrivals, limits = CASES[case]
                slos = [est+0.015 if s is None else s for s in limits]
                rows.append(dict(case=case,mode=mode,rep=rep,slos=slos,
                                 **trial(path,arrivals,slos,mode,est,ref)))
        result = dict(calibration_s=warm,estimate_s=est,window_s=WINDOW,
                      sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                      machine=platform.machine(),os=platform.system(),python=platform.python_version(),
                      ffmpeg=subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0],
                      reference=ref,trials=rows)
        Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
        for case in CASES:
            for mode in MODES:
                subset=[x for x in rows if x['case']==case and x['mode']==mode]
                print(case,mode,round(1000*statistics.median(x['seconds'] for x in subset),1),
                      sum(x['misses'] for x in subset),statistics.median(x['decoded_frames'] for x in subset))
if __name__=='__main__':
    main()

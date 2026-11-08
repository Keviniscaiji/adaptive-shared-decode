"""Stress a conservative window on late and close partners with the same FFmpeg harness."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
import json
import random
import subprocess
import sys
import tempfile
from time import monotonic
from window_experiment import W,H,N,run_decoder,trial


def main(output):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/'source.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i',f'testsrc2=size={W}x{H}:rate=30',
                        '-frames:v',str(N),'-c:v','libx264','-threads','1','-g','30','-bf','2',str(path)], check=True)
        targets = {str(i):set(range(i,N,10)) for i in range(3)}
        _, reference = run_decoder(path,targets,W,H)
        def service(n):
            start = monotonic()
            run_decoder(path,{str(i):targets[str(i)] for i in range(n)},W,H)
            return monotonic()-start
        solo = [service(1) for _ in range(5)]
        calibration = {}
        with ThreadPoolExecutor(max_workers=2) as pool:
            for n in (1,2,3):
                observations = []
                for _ in range(12):
                    other = pool.submit(service,1)
                    observations.append(service(n))
                    other.result()
                calibration[n] = observations
        bounds = {n:max(v)+.002 for n,v in calibration.items()}
        cases = [('late',[0,.040,.050],median(solo)+.015),
                 ('close',[0,.008,.016],max(bounds.values())+.015)]
        jobs=[(case,mode,rep) for case in cases for mode in ('independent','adaptive','guarded') for rep in range(7)]
        random.Random(604).shuffle(jobs)
        rows=[]
        for (case,arrivals,deadline),mode,rep in jobs:
            result=trial(path,arrivals,[deadline,1.,1.],mode,bounds if mode=='guarded' else median(solo),reference)
            rows.append(dict(case=case,mode=mode,rep=rep,deadline=deadline,**result))
        Path(output).write_text(json.dumps(dict(solo=solo,calibration=calibration,bounds=bounds,rows=rows),indent=1)+'\n')
if __name__=='__main__':
    main(sys.argv[1])

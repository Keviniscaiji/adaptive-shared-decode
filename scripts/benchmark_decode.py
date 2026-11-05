#!/usr/bin/env python3
"""Real FFmpeg baseline, not an adaptive runtime or TPU experiment.

Sequential independent decoders vs one decoder feeding exact sampled frames
to multiple checksum consumers. Includes process startup, RGB conversion,
stdout transport and consumer hashing. No inference, network or backpressure.
"""
import argparse
import hashlib
import json
import platform
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path


def run_decoder(video, consumers, width, height):
    digests = {name: hashlib.sha256() for name in consumers}
    delivered = {name: 0 for name in consumers}
    frame_bytes = width * height * 3
    count = 0
    command = ['ffmpeg', '-v', 'error', '-threads', '1', '-i', str(video),
               '-map', '0:v:0', '-an', '-sn', '-threads', '1', '-pix_fmt',
               'rgb24', '-f', 'rawvideo', 'pipe:1']
    with tempfile.TemporaryFile() as err:
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=err)
        try:
            while True:
                chunks, remaining = [], frame_bytes
                while remaining:
                    part = proc.stdout.read(remaining)
                    if not part:
                        break
                    chunks.append(part)
                    remaining -= len(part)
                if remaining == frame_bytes:
                    break
                if remaining:
                    raise RuntimeError('Truncated rawvideo frame')
                frame = b''.join(chunks)
                for name, indices in consumers.items():
                    if count in indices:
                        digests[name].update(count.to_bytes(8, 'big'))
                        digests[name].update(frame)
                        delivered[name] += 1
                count += 1
            if proc.wait(timeout=30):
                err.seek(0)
                raise RuntimeError(err.read().decode(errors='replace'))
        finally:
            proc.stdout.close()
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    return count, {name: dict(sha256=h.hexdigest(), frames=delivered[name])
                   for name, h in digests.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repeats', type=int, default=3)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    if args.repeats < 1:
        p.error('--repeats must be positive')
    for binary in ('ffmpeg', 'ffprobe'):
        if not shutil.which(binary):
            p.error(f'{binary} is required')
    width, height, frames = 320, 180, 180
    consumers = {'classification': set(range(0, frames, 15)),
                 'embedding': set(range(0, frames, 15)),
                 'ocr': set(range(0, frames, 30))}
    trials = []
    with tempfile.TemporaryDirectory(prefix='shared-decode-') as tmp:
        video = Path(tmp) / 'synthetic.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                        f'testsrc2=size={width}x{height}:rate=30', '-frames:v',
                        str(frames), '-c:v', 'libx264', '-threads', '1',
                        '-pix_fmt', 'yuv420p', '-g', '30', '-keyint_min', '30',
                        '-sc_threshold', '0', '-bf', '0', str(video)], check=True)
        # Warm OS file cache and decoder path equally; no cold-cache claim.
        run_decoder(video, consumers, width, height)
        for repeat in range(args.repeats):
            outputs = {}
            modes = ('independent', 'shared') if repeat % 2 == 0 else ('shared', 'independent')
            for mode in modes:
                start = time.perf_counter()
                decoded, checks = 0, {}
                groups = [consumers] if mode == 'shared' else [{k: v} for k, v in consumers.items()]
                for group in groups:
                    n, result = run_decoder(video, group, width, height)
                    decoded += n
                    checks.update(result)
                outputs[mode] = checks
                trials.append(dict(repeat=repeat, mode=mode,
                                   wall_seconds=time.perf_counter()-start,
                                   decoded_output_frames=decoded))
            if outputs['shared'] != outputs['independent']:
                raise AssertionError('Consumer frame identities differ')
            if any(result['frames'] != len(consumers[k]) for k, result in outputs['shared'].items()):
                raise AssertionError('Required frames missing')
    medians = {mode: statistics.median(t['wall_seconds'] for t in trials if t['mode'] == mode)
               for mode in ('independent', 'shared')}
    result = dict(kind='synthetic_ffmpeg_baseline_not_tpu',
                  platform=dict(os=platform.system(), release=platform.release(), machine=platform.machine()),
                  ffmpeg_version=subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, check=True).stdout.splitlines()[0],
                  workload=dict(width=width, height=height, frames=frames,
                                consumers={k: sorted(v) for k, v in consumers.items()},
                                decode_threads=1, independent_execution='sequential', file_cache='warm'),
                  trials=trials, median_wall_seconds=medians,
                  median_wall_ratio=medians['independent']/medians['shared'],
                  consumer_checksums=outputs['shared'], correctness='exact checksums matched in every repeat',
                  limitations=['Synthetic short video; aligned consumers; full sequential decoding.',
                               'Not a concurrent independent baseline, sparse GOP seeker, adaptive policy or TPU benchmark.',
                               'Wall time includes startup and Python transport/hash overhead; no CPU/memory benefit claim.'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(output=str(args.output), correctness=result['correctness'],
                          median_wall_seconds=medians, median_wall_ratio=result['median_wall_ratio']), indent=2))


if __name__ == '__main__':
    main()

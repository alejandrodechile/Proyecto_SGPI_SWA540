import argparse
import concurrent.futures
import json
import statistics
import time
import urllib.request


def request(url):
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=15) as response:
            response.read()
            ok = response.status == 200
    except Exception:
        ok = False
    return (time.perf_counter() - started) * 1000, ok

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000/incidents?skip=0&limit=100")
    parser.add_argument("--requests", type=int, default=1000)
    parser.add_argument("--concurrency", type=int, nargs="+", default=[10, 50])
    args = parser.parse_args()
    for workers in args.concurrency:
        start = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda _: request(args.url), range(args.requests)))
        elapsed = time.perf_counter() - start
        latencies = sorted(latency for latency, _ in results)
        errors = sum(not ok for _, ok in results)
        p95 = latencies[int(0.95 * (len(latencies) - 1))]
        print(json.dumps({
            "concurrency": workers, "requests": args.requests,
            "duration_s": round(elapsed, 3),
            "throughput_rps": round(args.requests / elapsed, 2),
            "avg_ms": round(statistics.mean(latencies), 2),
            "p95_ms": round(p95, 2), "errors": errors,
            "error_rate_pct": round(errors / args.requests * 100, 2)
        }))

if __name__ == "__main__":
    main()

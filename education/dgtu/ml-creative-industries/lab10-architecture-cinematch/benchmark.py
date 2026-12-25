#!/usr/bin/env python3
"""Reproducible synthetic microbenchmark for the in-memory popularity Ranker.

This measures Ranker construction and respond(), not HTTP, MovieLens loading,
SQLite feedback, or the complete Alpha deployment.
"""
import argparse
import json
import os
import platform
import random
import resource
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "lab11-module-cinematch"))
from module import Ranker


def rss_kib():
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except OSError:
        pass
    return None


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered) - 1, int((len(ordered) - 1) * p)))]


def run(args):
    rng = random.Random(args.seed)
    movies = {
        movie_id: {"title": f"Synthetic {movie_id}", "genres": "Drama"}
        for movie_id in range(1, args.movies + 1)
    }
    train = []
    seen = {}
    for user_id in range(1, args.users + 1):
        ids = rng.sample(range(1, args.movies + 1), args.ratings_per_user)
        seen[user_id] = set(ids)
        for timestamp, movie_id in enumerate(ids, 1):
            train.append((user_id, movie_id, rng.randint(1, 5), timestamp))

    rss_before = rss_kib()
    started = time.perf_counter()
    ranker = Ranker(movies, train, set(movies), f"synthetic-bench-{args.seed}")
    build_ms = (time.perf_counter() - started) * 1000
    rss_after_build = rss_kib()

    query_ids = [1 + (i % args.users) for i in range(args.warmup + args.samples)]
    for user_id in query_ids[:args.warmup]:
        code, result = ranker.respond({"user_id": user_id})
        assert code == 200 and len(result["results"]) <= 10

    durations = []
    for user_id in query_ids[args.warmup:]:
        started = time.perf_counter_ns()
        code, result = ranker.respond({"user_id": user_id})
        durations.append((time.perf_counter_ns() - started) / 1_000_000)
        assert code == 200
        ids = [item["movie_id"] for item in result["results"]]
        assert len(ids) == len(set(ids)) <= 10
        assert not (set(ids) & seen[user_id])

    peak_rss = max(rss_after_build or 0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    elapsed_s = sum(durations) / 1000
    return {
        "benchmark": "synthetic-in-memory-popularity-ranker",
        "scope": "Ranker.__init__ and Ranker.respond only; excludes HTTP, SQLite, data loading and filesystem",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "cpu_affinity_count": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
        "seed": args.seed,
        "movies": args.movies,
        "users": args.users,
        "ratings": len(train),
        "ratings_per_user": args.ratings_per_user,
        "warmup_requests": args.warmup,
        "measured_requests": args.samples,
        "ranker_build_ms": round(build_ms, 3),
        "respond_latency_ms": {
            "p50": round(percentile(durations, 0.50), 4),
            "p95": round(percentile(durations, 0.95), 4),
            "p99": round(percentile(durations, 0.99), 4),
            "max": round(max(durations), 4),
            "mean": round(statistics.fmean(durations), 4),
        },
        "respond_throughput_per_s": round(args.samples / elapsed_s, 2) if elapsed_s else None,
        "rss_kib_before_model": rss_before,
        "rss_kib_after_model": rss_after_build,
        "peak_rss_kib": peak_rss,
        "checks": "all responses status 200; no duplicate or seen recommendations",
        "limitations": [
            "synthetic data, not MovieLens",
            "microbenchmark of in-memory ranker, not end-to-end Alpha",
            "results describe this execution container only",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--movies", type=int, default=10000)
    parser.add_argument("--users", type=int, default=610)
    parser.add_argument("--ratings-per-user", type=int, default=160)
    parser.add_argument("--warmup", type=int, default=100)
    parser.add_argument("--samples", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="benchmark_results.json")
    options = parser.parse_args()
    if options.movies < 10 or options.users < 1 or not 1 <= options.ratings_per_user < options.movies:
        parser.error("require movies >= 10, users >= 1, and 1 <= ratings-per-user < movies")
    report = run(options)
    Path(options.output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

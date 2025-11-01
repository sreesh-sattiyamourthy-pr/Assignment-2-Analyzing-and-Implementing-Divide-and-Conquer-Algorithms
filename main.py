"""
compare_sorts.py
Compares Merge Sort and Quick Sort (last pivot) using execution time and memory usage.
Generates CSV results and saves time/memory comparison graphs as PNG files.
"""

import random
import time
import tracemalloc
import statistics
import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# Allow deep recursion for large n
sys.setrecursionlimit(1000000)

# ================================
# Sorting Algorithms
# ================================

def merge_sort(arr):
    """Recursive Merge Sort (divide and conquer)."""
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    i = j = 0
    merged = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort_last_pivot(arr):
    """Recursive Quick Sort using the last element as pivot."""
    if len(arr) <= 1:
        return arr
    pivot = arr[-1]
    less = [x for x in arr[:-1] if x <= pivot]
    greater = [x for x in arr[:-1] if x > pivot]
    return quick_sort_last_pivot(less) + [pivot] + quick_sort_last_pivot(greater)


# ================================
# Benchmarking Function
# ================================

def benchmark_sort(fn, data):
    """Benchmark sorting function (returns time in seconds and peak memory in KiB)."""
    tracemalloc.start()
    start = time.perf_counter()
    _ = fn(data.copy())
    end = time.perf_counter()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return end - start, peak / 1024


# ================================
# Experiment Setup
# ================================

def run_comparison():
    sizes = [500, 2000, 5000, 10000]
    datasets = {
        "random": lambda n: [random.randint(0, 10**6) for _ in range(n)],
        "sorted": lambda n: list(range(n)),
        "reverse": lambda n: list(range(n, 0, -1))
    }

    algorithms = {
        "Merge Sort": merge_sort,
        "Quick Sort (last pivot)": quick_sort_last_pivot
    }

    trials = 3
    results = []

    for alg_name, alg_fn in algorithms.items():
        for dtype, gen in datasets.items():
            for n in sizes:
                times, mems = [], []
                for _ in range(trials):
                    arr = gen(n)
                    t, mem = benchmark_sort(alg_fn, arr)
                    times.append(t)
                    mems.append(mem)
                results.append({
                    "Algorithm": alg_name,
                    "Dataset": dtype,
                    "n": n,
                    "time_mean_s": statistics.mean(times),
                    "mem_mean_kib": statistics.mean(mems)
                })
                print(f"{alg_name} | {dtype} | n={n}: {statistics.mean(times):.4f}s, {statistics.mean(mems):.1f}KiB")

    # Create DataFrame
    df = pd.DataFrame(results)
    os.makedirs("results", exist_ok=True)
    csv_path = os.path.join("results", "benchmark_results.csv")
    df.to_csv(csv_path, index=False)
    print(f"\nSaved CSV results to: {csv_path}")

    # ================================
    # Plotting
    # ================================

    for dtype in datasets.keys():
        df_sub = df[df["Dataset"] == dtype]

        # --- Time plot ---
        plt.figure(figsize=(6, 4))
        for alg in algorithms.keys():
            row = df_sub[df_sub["Algorithm"] == alg]
            plt.plot(row["n"], row["time_mean_s"], marker="o", label=alg)
        plt.title(f"Execution Time vs Input Size — {dtype}")
        plt.xlabel("Input size (n)")
        plt.ylabel("Time (seconds)")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join("results", f"time_{dtype}.png"))
        plt.close()

        # --- Memory plot ---
        plt.figure(figsize=(6, 4))
        for alg in algorithms.keys():
            row = df_sub[df_sub["Algorithm"] == alg]
            plt.plot(row["n"], row["mem_mean_kib"], marker="o", label=alg)
        plt.title(f"Peak Memory vs Input Size — {dtype}")
        plt.xlabel("Input size (n)")
        plt.ylabel("Peak Memory (KiB)")
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join("results", f"memory_{dtype}.png"))
        plt.close()

    print("Graphs saved to 'results/' folder.")



if __name__ == "__main__":
    run_comparison()

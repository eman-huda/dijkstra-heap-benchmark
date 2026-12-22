# Dijkstra heap benchmark: Binary vs Fibonacci vs Hollow

Three priority queues built from scratch in Python and benchmarked inside the same implementation of Dijkstra's algorithm.

Fibonacci and Hollow heaps have a better theoretical bound for `decrease_key` than a Binary heap. This project measures whether that advantage appears in practice on road network graphs.

## Features

- Binary, Fibonacci and Hollow heaps with a shared interface
- One Dijkstra implementation that accepts any of the three heaps
- Single-source and all-pairs shortest paths
- Timing for each `insert`, `extract_min` and `decrease_key` call
- A profiler that tests the heaps with random operations, independent of any graph
- Plotly drawings of Binary and Fibonacci heap structure

## Time complexity

| Operation | Binary | Fibonacci | Hollow |
|---|---|---|---|
| Insert | O(log n) | O(1) | O(1) amortised |
| Find-min | O(1) | O(1) | O(1) |
| Extract-min | O(log n) | O(log n) amortised | O(log n) amortised |
| Decrease-key | O(log n) | O(1) amortised | O(1) amortised |

## Project structure

```text
src/
├── binary_heap.py           Array-based Binary heap
├── fibonacci_heap.py        Fibonacci heap with cascading cuts
├── hollow_heap.py           Hollow heap with lazy deletion
├── graph.py                 Graph loading, saving and random generation
├── dijkstra.py              Single-source and all-pairs Dijkstra
├── performance_analyzer.py  Runtime, memory and heap statistics
├── operation_profiler.py    Random operation benchmark
└── heap_visualizer.py       Plotly heap drawings
```

## Setup

Requires Python 3 and Git.

```bash
git clone https://github.com/YOUR_USERNAME/dijkstra-heap-benchmark.git
cd dijkstra-heap-benchmark
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Run these examples from the repository root.

### Compare all three heaps

```python
from src.graph import Graph
from src.dijkstra import compare_heaps_single_source

graph = Graph.generate_random_graph(200, density=0.1)
compare_heaps_single_source(graph, source=0)
```

### Save a performance report

```python
from src.graph import Graph
from src.binary_heap import BinaryHeap
from src.performance_analyzer import PerformanceAnalyzer

graph = Graph.generate_random_graph(200, density=0.1)
analyzer = PerformanceAnalyzer()
analyzer.analyze_heap("Binary Heap", BinaryHeap, graph, source_node=0)
analyzer.save_results("results.txt")
```

Leave out `source_node` to run all-pairs shortest paths.

### Profile random operations

```python
from src.binary_heap import BinaryHeap
from src.operation_profiler import OperationProfiler

profiler = OperationProfiler()
profiler.profile_heap("Binary Heap", BinaryHeap, num_operations=10000)
```

The mix is 40% insert, 30% extract-min and 30% decrease-key.

### Draw a heap

```python
from src.binary_heap import BinaryHeap
from src.heap_visualizer import HeapVisualizer

heap = BinaryHeap()
for key in [5, 3, 8, 1]:
    heap.insert(key, f"item-{key}")

HeapVisualizer.visualize_binary_heap(heap).write_html("heap.html")
```

## Graph file format

Each line holds one directed edge as `source target weight`. Vertices are integers starting from 0, and weights must not be negative. Lines that start with `#` are ignored.

```text
# source target weight
0 1 4.5
1 2 3.0
```

Load a file with `Graph.load_road_network("data/your_graph.txt")`. Add each edge in both directions for an undirected graph. The datasets are not included in this repository.

## Results

These timings come from one set of runs on road network data. They will differ on other machines.

### Single-source Dijkstra: 43,620 vertices, 91,542 edges

| Heap | Insert (μs) | Extract-min (μs) | Decrease-key (μs) | Total runtime (s) |
|---|---|---|---|---|
| Binary | 1.98 | **5.43** | 6.22 | 0.801 |
| Fibonacci | **1.37** | 17.78 | **1.52** | 16.112* |
| Hollow | 3.22 | 8.76 | 1.77 | **0.783** |

### All-pairs Dijkstra: 5,000 vertices, 4,136 edges

| Heap | Insert (μs) | Extract-min (μs) | Decrease-key (μs) | Total runtime (s) |
|---|---|---|---|---|
| Binary | **1.26** | **1.24** | 9.08 | **132.7** |
| Fibonacci | 1.51 | 8.61 | **2.21** | 1,081.8* |
| Hollow | 1.81 | 3.32 | 2.35 | 193.4 |

### 100,000 random operations

| Heap | Insert (μs) | Extract-min (μs) | Decrease-key (μs) |
|---|---|---|---|
| Binary | 8.48 | 13.35 | 1.89 |
| Fibonacci | **3.32** | 12.97 | **1.30** |
| Hollow | 3.38 | **8.56** | 2.52 |

\* **Fibonacci total runtime includes measurement overhead.** The benchmark samples heap height every 100 extractions, and `FibonacciHeap.get_height()` walks the tree each time. On a synthetic graph of the same size, one run took 7.93 s with sampling and 0.33 s without it. Use the per-operation columns to compare the heaps.

### What the results show

- Fibonacci and Hollow heaps had faster `decrease_key` calls than the Binary heap in both Dijkstra experiments.
- The Binary heap had the fastest `extract_min` calls in both Dijkstra experiments, which offset its slower `decrease_key`.
- Binary and Hollow heaps finished the single-source run within 0.02 s of each other.
- The ranking changed with the workload. Hollow had the fastest `extract_min` under random operations.

## Known limitations

- Height sampling inflates the total runtime of the Fibonacci heap, as described above.
- Hollow heap height is an estimate based on the rank of the root.
- Hollow heap drawings are not supported yet.
- Memory is measured as the change in process memory, so small runs can report 0 MB.
- All-pairs runs are sequential.

## Contributors

- Eman Ul Huda
- Maryam Fatima
- Eman Ihsan

Built for the Design and Analysis of Algorithms course at the National University of Computer and Emerging Sciences, Islamabad.
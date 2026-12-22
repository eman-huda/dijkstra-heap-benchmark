import sys


import sys

def dijkstra(graph, source, heap_class, capture_snapshots=False, progress_callback=None):
    """
    Universal Dijkstra implementation that works identically for all heap types.
    Optionally reports progress via progress_callback(progress, current, total).
    """
    heap = heap_class()
    distances = {i: sys.maxsize for i in range(graph.num_vertices)}
    distances[source] = 0
    
    heap_nodes = {}
    max_height = 0  # Track max height during execution
    
    # Track evolution
    evolution = {
        'heights': [],
        'num_trees': [],
        'sizes': []
    }
    
    snapshots = []
    
    # Insert all vertices
    for v in range(graph.num_vertices):
        if v == source:
            heap_nodes[v] = heap.insert(0, v)
        else:
            heap_nodes[v] = heap.insert(sys.maxsize, v)
    
    # Calculate initial height WHILE HEAP IS FULL
    if hasattr(heap, 'get_height'):
        initial_height = heap.get_height()
        max_height = initial_height
        evolution['heights'].append(initial_height)
    else:
        evolution['heights'].append(0)
    
    # Capture snapshot after initial insertion (if requested)
    if capture_snapshots and hasattr(heap, 'get_snapshot'):
        snapshots.append({
            'stage': 'after_insert',
            'operation_count': 0,
            'snapshot': heap.get_snapshot()
        })
    
    # Record initial state
    evolution['num_trees'].append(getattr(heap, 'num_trees', 1))
    evolution['sizes'].append(getattr(heap, 'size', getattr(heap, 'num_nodes', 0)))
    
    operation_count = 0
    visited_count = 0
    total_vertices = graph.num_vertices
    
    # Main Dijkstra loop
    while not heap.is_empty():
        min_node = heap.extract_min()
        if min_node is None:
            break
        
        u = min_node.value
        visited_count += 1

        # Progress callback: how many vertices have been settled
        if progress_callback is not None:
            progress = visited_count / total_vertices
            progress_callback(progress, visited_count, total_vertices)
        
        # Capture snapshot (if requested)
        if capture_snapshots and operation_count < 5 and hasattr(heap, 'get_snapshot'):
            snapshots.append({
                'stage': f'after_extract_{operation_count}',
                'operation_count': operation_count,
                'snapshot': heap.get_snapshot()
            })
        
        # Relax edges
        for v, weight in graph.get_neighbors(u):
            new_dist = distances[u] + weight
            
            if new_dist < distances[v]:
                distances[v] = new_dist
                
                # Decrease key - handle return value uniformly
                new_node = heap.decrease_key(heap_nodes[v], new_dist)
                if new_node is not None:
                    heap_nodes[v] = new_node
        
        # Track evolution periodically - SAMPLE HEIGHT DURING EXECUTION
        operation_count += 1
        if operation_count % 100 == 0:
            if hasattr(heap, 'get_height'):
                current_height = heap.get_height()
                max_height = max(max_height, current_height)
                evolution['heights'].append(current_height)
            else:
                evolution['heights'].append(0)
            
            evolution['num_trees'].append(getattr(heap, 'num_trees', 1))
            evolution['sizes'].append(getattr(heap, 'size', getattr(heap, 'num_nodes', 0)))
    
    # Store the maximum height we tracked during execution
    heap.max_height = max_height
    
    # Return results
    if capture_snapshots:
        return distances, heap, evolution, snapshots
    else:
        return distances, heap, evolution


def all_pairs_shortest_path_with_progress(graph, heap_class, progress_callback=None):
    """
    Run Dijkstra from every vertex.
    Works uniformly for all heap types.
    """
    all_distances = {}
    total_heap = heap_class()
    
    max_height_overall = 0
    max_trees_overall = 0
    all_evolution_data = []
    
    total_sources = graph.num_vertices
    
    for source in range(graph.num_vertices):
        # Run single-source Dijkstra
        distances, heap, evolution = dijkstra(graph, source, heap_class, capture_snapshots=False)
        all_distances[source] = distances
        
        # Track maximum height across all runs
        if hasattr(heap, 'max_height') and heap.max_height > 0:
            max_height_overall = max(max_height_overall, heap.max_height)
        
        # Track maximum trees across all runs
        if hasattr(heap, 'max_trees') and heap.max_trees > 0:
            max_trees_overall = max(max_trees_overall, heap.max_trees)
        
        # Accumulate timing statistics
        stats = heap.get_stats()
        total_heap.insert_time += stats['insert_time']
        total_heap.extract_min_time += stats['extract_min_time']
        total_heap.decrease_key_time += stats['decrease_key_time']
        total_heap.insert_count += stats['insert_count']
        total_heap.extract_min_count += stats['extract_min_count']
        total_heap.decrease_key_count += stats['decrease_key_count']
        
        # Sample evolution data
        if source % max(1, total_sources // 10) == 0:
            all_evolution_data.append({
                'source': source,
                'evolution': evolution
            })
        
        # Progress callback
        if progress_callback:
            progress = (source + 1) / total_sources
            progress_callback(progress, source + 1, total_sources)
    
    # Set overall statistics
    total_heap.max_height = max_height_overall
    total_heap.max_trees = max_trees_overall
    
    return all_distances, total_heap, all_evolution_data
def single_source_analysis(graph, source, heap_class):
    """
    Run single-source Dijkstra and return formatted results.
    This is what you'll use instead of all_pairs.
    
    Args:
        graph: Graph object
        source: Source vertex (int)
        heap_class: BinaryHeap, FibonacciHeap, or HollowHeap
    
    Returns:
        dict: Complete analysis results
    """
    import time
    
    # Time the entire operation
    start_time = time.time()
    
    # Run Dijkstra from single source
    distances, heap, evolution = dijkstra(graph, source, heap_class, capture_snapshots=False)
    
    total_runtime = time.time() - start_time
    
    # Get heap statistics
    stats = heap.get_stats()
    
    # Format results
    result = {
        'source': source,
        'nodes': graph.num_vertices,
        'edges': len(graph.edges),
        'total_runtime': total_runtime,
        'avg_insert_time': (stats['insert_time'] / stats['insert_count']) if stats['insert_count'] > 0 else 0,
        'avg_extract_min_time': (stats['extract_min_time'] / stats['extract_min_count']) if stats['extract_min_count'] > 0 else 0,
        'avg_decrease_key_time': (stats['decrease_key_time'] / stats['decrease_key_count']) if stats['decrease_key_count'] > 0 else 0,
        'height': getattr(heap, 'max_height', stats.get('height', 0)),
        'num_trees': getattr(heap, 'max_trees', stats.get('num_trees', 0)),
        'insert_count': stats['insert_count'],
        'extract_min_count': stats['extract_min_count'],
        'decrease_key_count': stats['decrease_key_count'],
        'distances': distances,  # Optional: all shortest distances from source
        'evolution': evolution,   # Optional: evolution data
    }
    
    return result


def compare_heaps_single_source(graph, source=0):
    """
    Compare all three heaps on single-source Dijkstra.
    
    Args:
        graph: Graph object
        source: Source vertex (default 0)
    
    Returns:
        dict: Results for all heaps
    """
    from src.binary_heap import BinaryHeap
    from src.fibonacci_heap import FibonacciHeap
    from src.hollow_heap import HollowHeap
    
    heaps = [
        ("Binary Heap", BinaryHeap),
        ("Fibonacci Heap", FibonacciHeap),
        ("Hollow Heap", HollowHeap),
    ]
    
    results = {}
    
    print(f"Graph: {graph.num_vertices} vertices, {len(graph.edges)} edges")
    print(f"Source vertex: {source}\n")
    print("="*80)
    
    for heap_name, heap_class in heaps:
        print(f"\nTesting {heap_name}...")
        
        result = single_source_analysis(graph, source, heap_class)
        results[heap_name] = result
        
        # Print results
        print(f"  ✓ Total Runtime:  {result['total_runtime']:.4f}s")
        print(f"    Insert:         {result['avg_insert_time']*1e6:.2f}μs")
        print(f"    Extract-Min:    {result['avg_extract_min_time']*1e6:.2f}μs")
        print(f"    Decrease-Key:   {result['avg_decrease_key_time']*1e6:.2f}μs")
        print(f"    Height:         {result['height']}")
        print(f"    #Trees:         {result['num_trees']}")
    
    print("\n" + "="*80)
    return results
def dijkstra_single_source_with_progress(graph, source, heap_class, progress_callback=None):
    """
    Run Dijkstra's algorithm from a single source and match the tuple result
    format of all_pairs_shortest_path_with_progress.
    Parameters:
        graph (Graph): The graph object
        source (int): Source node index
        heap_class (type): The heap class to use
        progress_callback (callable or None): (optional) Function for progress updates

    Returns:
        tuple: (all_distances, heap, evolution_data)
            - all_distances: List with one element (the distances dict from source)
            - heap: The heap used for this run
            - evolution_data: The heap's evolution data
    """
    # Optionally, call the callback at 100% done after single call
    if progress_callback is not None:
        progress_callback(1.0, 1, 1)

    # Use your existing dijkstra function.
    distances, heap, evolution = dijkstra(
        graph,
        source,
        heap_class,
        capture_snapshots=False
    )

    # To match all_pairs output, wrap in a list
    all_distances = [distances]
    return all_distances, heap, evolution

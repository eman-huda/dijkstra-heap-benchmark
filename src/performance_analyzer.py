import time
import sys
import psutil
import os


class PerformanceAnalyzer:
    def __init__(self):
        self.results = {}
    
    def analyze_heap(self, heap_name, heap_class, graph, progress_callback=None, source_node=None):
        """
        If source_node is None  -> run all-pairs Dijkstra (current behaviour).
        If source_node is an int -> run single-source Dijkstra from that node.
        """
        print(f"\n{'='*60}")
        print(f"Analyzing {heap_name}...")
        print(f"{'='*60}")
        
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / 1024 / 1024
        
        start_time = time.time()
        all_distances, heap, evolution_data = self._run_dijkstra(
            graph,
            heap_class,
            progress_callback,
            source_node=source_node
        )
        end_time = time.time()
        
        mem_after = process.memory_info().rss / 1024 / 1024
        memory_used = max(0, mem_after - mem_before)
        
        total_runtime = end_time - start_time
        stats = heap.get_stats()
        
        avg_insert = (stats['insert_time'] * 1e6 / stats['insert_count']) if stats['insert_count'] > 0 else 0
        avg_extract = (stats['extract_min_time'] * 1e6 / stats['extract_min_count']) if stats['extract_min_count'] > 0 else 0
        avg_decrease = (stats['decrease_key_time'] * 1e6 / stats['decrease_key_count']) if stats['decrease_key_count'] > 0 else 0
        
        result = {
            'heap_name': heap_name,
            'nodes': graph.num_vertices,
            'edges': len(graph.edges),
            'avg_insert_time': avg_insert,
            'avg_extract_min_time': avg_extract,
            'avg_decrease_key_time': avg_decrease,
            'total_runtime': total_runtime,
            'memory_usage': memory_used,
            'height': stats['height'],
            'num_trees': stats['num_trees'],
            'insert_count': stats['insert_count'],
            'extract_min_count': stats['extract_min_count'],
            'decrease_key_count': stats['decrease_key_count'],
            'evolution_data': evolution_data
        }
        
        if 'cascading_cuts' in stats:
            result['cascading_cuts'] = stats['cascading_cuts']
        
        self.results[heap_name] = result
        
        print(f"✓ {heap_name} analysis complete!")
        print(f"  Total Runtime: {total_runtime:.4f}s")
        print(f"  Memory Used: {memory_used:.2f} MB")
        print(f"  Heap Height: {stats['height']}")
        
        return result
    
    def _run_dijkstra(self, graph, heap_class, progress_callback=None, source_node=None):
        if source_node is None:
            # existing behaviour: all-pairs
            from src.dijkstra import all_pairs_shortest_path_with_progress
            return all_pairs_shortest_path_with_progress(graph, heap_class, progress_callback)
        else:
            # single-source mode (we'll define this next)
            from src.dijkstra import dijkstra_single_source_with_progress
            return dijkstra_single_source_with_progress(graph, source_node, heap_class, progress_callback)

    
    def get_comparison_data(self):
        return self.results
    
    def save_results(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*100 + "\n")
            f.write("HEAP PERFORMANCE ANALYSIS RESULTS\n")
            f.write("="*100 + "\n\n")
            
            for heap_name, result in self.results.items():
                f.write(f"\n{heap_name}\n")
                f.write("-"*100 + "\n")
                f.write(f"{'Metric':<30} {'Value':<20}\n")
                f.write("-"*100 + "\n")
                f.write(f"{'Nodes':<30} {result['nodes']:<20}\n")
                f.write(f"{'Edges':<30} {result['edges']:<20}\n")
                f.write(f"{'Avg Insert Time (us)':<30} {result['avg_insert_time']:<20.4f}\n")
                f.write(f"{'Avg Extract-Min Time (us)':<30} {result['avg_extract_min_time']:<20.4f}\n")
                f.write(f"{'Avg Decrease-Key Time (us)':<30} {result['avg_decrease_key_time']:<20.4f}\n")
                f.write(f"{'Total Runtime (s)':<30} {result['total_runtime']:<20.4f}\n")
                f.write(f"{'Memory Usage (MB)':<30} {result['memory_usage']:<20.2f}\n")
                f.write(f"{'Heap Height':<30} {result['height']:<20}\n")
                f.write(f"{'Number of Trees':<30} {result['num_trees']:<20}\n")
                
                if 'cascading_cuts' in result:
                    f.write(f"{'Cascading Cuts':<30} {result['cascading_cuts']:<20}\n")
                
                f.write("\n")
            
            f.write("\n" + "="*100 + "\n")
            f.write("COMPARISON TABLE\n")
            f.write("="*100 + "\n\n")
            
            headers = ['Heap Type', 'Nodes', 'Edges', 'Insert (us)', 'Extract-Min (us)', 
                      'Decrease-Key (us)', 'Runtime (s)', 'Memory (MB)', 'Height', '#Trees']
            
            f.write(f"{headers[0]:<15} {headers[1]:<8} {headers[2]:<8} {headers[3]:<12} "
                   f"{headers[4]:<15} {headers[5]:<16} {headers[6]:<12} {headers[7]:<12} "
                   f"{headers[8]:<8} {headers[9]:<8}\n")
            f.write("-"*100 + "\n")
            
            for heap_name, result in self.results.items():
                f.write(f"{heap_name:<15} {result['nodes']:<8} {result['edges']:<8} "
                       f"{result['avg_insert_time']:<12.4f} {result['avg_extract_min_time']:<15.4f} "
                       f"{result['avg_decrease_key_time']:<16.4f} {result['total_runtime']:<12.4f} "
                       f"{result['memory_usage']:<12.2f} {result['height']:<8} {result['num_trees']:<8}\n")
            
            f.write("\n")

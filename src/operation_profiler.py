import time
import random
import sys

class OperationProfiler:
    """
    Standalone operation profiling - test heap operations independently
    from graph algorithms.
    """
    
    def __init__(self):
        self.results = {}
    
    def profile_heap(self, heap_name, heap_class, num_operations=100000):
        """
        Generate random operations and profile each type.
        
        Operations:
        - 40% insert
        - 30% extract-min
        - 30% decrease-key
        """
        print(f"\n{'='*60}")
        print(f"Profiling {heap_name} with {num_operations} operations")
        print(f"{'='*60}")
        
        heap = heap_class()
        node_list = []  # Keep track of nodes for decrease-key
        
        insert_times = []
        extract_times = []
        decrease_times = []
        
        operation_counts = {
            'insert': 0,
            'extract_min': 0,
            'decrease_key': 0
        }
        
        # Seed heap with some initial values
        for i in range(1000):
            node = heap.insert(random.randint(1, 10000), i)
            node_list.append(node)
        
        # Generate random operations
        for _ in range(num_operations):
            op_type = random.choices(
                ['insert', 'extract_min', 'decrease_key'],
                weights=[0.4, 0.3, 0.3]
            )[0]
            
            if op_type == 'insert':
                start = time.perf_counter()
                key = random.randint(1, 10000)
                node = heap.insert(key, len(node_list))
                elapsed = (time.perf_counter() - start) * 1e6  # microseconds
                
                insert_times.append(elapsed)
                node_list.append(node)
                operation_counts['insert'] += 1
            
            elif op_type == 'extract_min' and not heap.is_empty():
                start = time.perf_counter()
                min_node = heap.extract_min()
                elapsed = (time.perf_counter() - start) * 1e6
                
                extract_times.append(elapsed)
                operation_counts['extract_min'] += 1
                
                # Remove extracted node from tracking
                if min_node and min_node in node_list:
                    node_list.remove(min_node)
            
            elif op_type == 'decrease_key' and node_list:
                # Pick random node and decrease its key
                node = random.choice(node_list)
                new_key = max(1, node.key - random.randint(1, 100))
                
                start = time.perf_counter()
                new_node = heap.decrease_key(node, new_key)
                elapsed = (time.perf_counter() - start) * 1e6
                
                decrease_times.append(elapsed)
                operation_counts['decrease_key'] += 1
                
                # Update node reference for Hollow Heap
                if new_node is not None and new_node != node:
                    try:
                        idx = node_list.index(node)
                        node_list[idx] = new_node
                    except ValueError:
                        pass
        
        # Calculate statistics
        result = {
            'heap_name': heap_name,
            'total_operations': num_operations,
            'insert_count': operation_counts['insert'],
            'extract_min_count': operation_counts['extract_min'],
            'decrease_key_count': operation_counts['decrease_key'],
            'avg_insert_time': sum(insert_times) / len(insert_times) if insert_times else 0,
            'avg_extract_min_time': sum(extract_times) / len(extract_times) if extract_times else 0,
            'avg_decrease_key_time': sum(decrease_times) / len(decrease_times) if decrease_times else 0,
            'min_insert_time': min(insert_times) if insert_times else 0,
            'max_insert_time': max(insert_times) if insert_times else 0,
            'min_extract_time': min(extract_times) if extract_times else 0,
            'max_extract_time': max(extract_times) if extract_times else 0,
            'min_decrease_time': min(decrease_times) if decrease_times else 0,
            'max_decrease_time': max(decrease_times) if decrease_times else 0,
        }
        
        self.results[heap_name] = result
        
        print(f"✓ {heap_name} profiling complete!")
        print(f"  Insert: {result['avg_insert_time']:.4f} μs (count: {result['insert_count']})")
        print(f"  Extract-Min: {result['avg_extract_min_time']:.4f} μs (count: {result['extract_min_count']})")
        print(f"  Decrease-Key: {result['avg_decrease_key_time']:.4f} μs (count: {result['decrease_key_count']})")
        
        return result
    
    def save_results(self, filename):
        """Save profiling results to file."""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*100 + "\n")
            f.write("OPERATION PROFILING RESULTS\n")
            f.write("="*100 + "\n\n")
            
            for heap_name, result in self.results.items():
                f.write(f"\n{heap_name}\n")
                f.write("-"*100 + "\n")
                f.write(f"Total Operations: {result['total_operations']}\n")
                f.write(f"Insert Count: {result['insert_count']}\n")
                f.write(f"Extract-Min Count: {result['extract_min_count']}\n")
                f.write(f"Decrease-Key Count: {result['decrease_key_count']}\n\n")
                
                f.write(f"{'Operation':<20} {'Avg Time (μs)':<15} {'Min Time (μs)':<15} {'Max Time (μs)':<15}\n")
                f.write("-"*100 + "\n")
                f.write(f"{'Insert':<20} {result['avg_insert_time']:<15.4f} {result['min_insert_time']:<15.4f} {result['max_insert_time']:<15.4f}\n")
                f.write(f"{'Extract-Min':<20} {result['avg_extract_min_time']:<15.4f} {result['min_extract_time']:<15.4f} {result['max_extract_time']:<15.4f}\n")
                f.write(f"{'Decrease-Key':<20} {result['avg_decrease_key_time']:<15.4f} {result['min_decrease_time']:<15.4f} {result['max_decrease_time']:<15.4f}\n")
                f.write("\n")

import time

class BinaryHeapNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.index = -1  # Position in heap array

class BinaryHeap:
    def __init__(self):
        self.heap = []
        self.size = 0
        self.insert_time = 0
        self.extract_min_time = 0
        self.decrease_key_time = 0
        self.insert_count = 0
        self.extract_min_count = 0
        self.decrease_key_count = 0
    
    def _parent(self, i):
        return (i - 1) // 2
    
    def _left(self, i):
        return 2 * i + 1
    
    def _right(self, i):
        return 2 * i + 2
    
    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.heap[i].index = i
        self.heap[j].index = j
    
    def _heapify_up(self, i):
        while i > 0 and self.heap[self._parent(i)].key > self.heap[i].key:
            parent = self._parent(i)
            self._swap(i, parent)
            i = parent
    
    def _heapify_down(self, i):
        min_index = i
        left = self._left(i)
        right = self._right(i)
        
        if left < self.size and self.heap[left].key < self.heap[min_index].key:
            min_index = left
        
        if right < self.size and self.heap[right].key < self.heap[min_index].key:
            min_index = right
        
        if i != min_index:
            self._swap(i, min_index)
            self._heapify_down(min_index)
    
    def insert(self, key, value):
        start = time.perf_counter()
        node = BinaryHeapNode(key, value)
        node.index = self.size
        self.heap.append(node)
        self.size += 1
        self._heapify_up(self.size - 1)
        self.insert_time += time.perf_counter() - start
        self.insert_count += 1
        return node
    
    def find_min(self):
        if self.size == 0:
            return None
        return self.heap[0]
    
    def extract_min(self):
        start = time.perf_counter()
        if self.size == 0:
            return None
        
        min_node = self.heap[0]
        self.heap[0] = self.heap[self.size - 1]
        self.heap[0].index = 0
        self.heap.pop()
        self.size -= 1
        
        if self.size > 0:
            self._heapify_down(0)
        
        self.extract_min_time += time.perf_counter() - start
        self.extract_min_count += 1
        return min_node
    
    def decrease_key(self, node, new_key):
        start = time.perf_counter()
        if new_key > node.key:
            self.decrease_key_time += time.perf_counter() - start
            self.decrease_key_count += 1
            return node  # ← Return the same node
        
        node.key = new_key
        self._heapify_up(node.index)
        self.decrease_key_time += time.perf_counter() - start
        self.decrease_key_count += 1
        return node  # ← Return the same node

    
    def is_empty(self):
        return self.size == 0
    
    def get_height(self):
        if self.size == 0:
            return 0
        import math
        return math.floor(math.log2(self.size)) + 1
    
    def get_snapshot(self):
        """Get current heap state for visualization."""
        return {
            'type': 'binary',
            'heap_ref': self,
            'size': self.size,
            'nodes': self.heap[:min(self.size, 50)] if self.size > 0 else []
        }


    
    def get_stats(self):
        # Calculate height if not already set
        if not hasattr(self, 'max_height') or self.max_height == 0:
            self.max_height = self.get_height()
        
        return {
            'height': self.max_height,
            'num_trees': 1,
            'insert_time': self.insert_time,
            'extract_min_time': self.extract_min_time,
            'decrease_key_time': self.decrease_key_time,
            'insert_count': self.insert_count,
            'extract_min_count': self.extract_min_count,
            'decrease_key_count': self.decrease_key_count
        }




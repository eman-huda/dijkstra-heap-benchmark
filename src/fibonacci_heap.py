import time
import math


class FibonacciHeapNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.degree = 0
        self.parent = None
        self.child = None
        self.mark = False
        self.left = self
        self.right = self


class FibonacciHeap:
    def __init__(self):
        self.min_node = None
        self.num_nodes = 0
        self.num_trees = 0
        self.max_trees = 0
        self.max_height = 0
        self.insert_time = 0
        self.extract_min_time = 0
        self.decrease_key_time = 0
        self.insert_count = 0
        self.extract_min_count = 0
        self.decrease_key_count = 0
        self.cascading_cuts = 0

    def insert(self, key, value):
        start = time.perf_counter()
        node = FibonacciHeapNode(key, value)
        
        if self.min_node is None:
            self.min_node = node
            self.num_trees = 1
        else:
            # Insert into root list
            node.left = self.min_node
            node.right = self.min_node.right
            self.min_node.right.left = node
            self.min_node.right = node
            self.num_trees += 1
            
            if node.key < self.min_node.key:
                self.min_node = node
        
        self.max_trees = max(self.max_trees, self.num_trees)
        self.num_nodes += 1
        self.insert_time += time.perf_counter() - start
        self.insert_count += 1
        return node

    def find_min(self):
        return self.min_node

    def _remove_from_root_list(self, node):
        if node == node.right:
            self.min_node = None
            self.num_trees = 0
        else:
            node.left.right = node.right
            node.right.left = node.left
            if node == self.min_node:
                self.min_node = node.right
            self.num_trees -= 1

    def _link(self, child_node, parent_node):
        """Make child_node a child of parent_node."""
        # Remove child from root list
        self._remove_from_root_list(child_node)
        
        # Make child_node a child of parent_node
        child_node.left = child_node
        child_node.right = child_node
        child_node.parent = parent_node
        
        if parent_node.child is None:
            parent_node.child = child_node
        else:
            child_node.left = parent_node.child
            child_node.right = parent_node.child.right
            parent_node.child.right.left = child_node
            parent_node.child.right = child_node
        
        parent_node.degree += 1
        child_node.mark = False

    def _consolidate(self):
        if self.num_nodes == 0:
            return
        
        max_degree = int(math.log2(self.num_nodes)) + 1
        degree_table = [None] * (max_degree + 1)
        
        # Collect all root nodes first
        roots = []
        current = self.min_node
        if current is not None:
            while True:
                roots.append(current)
                current = current.right
                if current == self.min_node:
                    break
        
        # Consolidate
        for current in roots:
            degree = current.degree
            
            while degree < len(degree_table) and degree_table[degree] is not None:
                other = degree_table[degree]
                
                # Make sure current has smaller key
                if current.key > other.key:
                    current, other = other, current
                
                # Link other under current
                self._link(other, current)
                degree_table[degree] = None
                degree += 1
            
            if degree < len(degree_table):
                degree_table[degree] = current
        
        # Rebuild root list from degree table
        self.min_node = None
        self.num_trees = 0
        
        for node in degree_table:
            if node is not None:
                # Clear parent and reset circular links
                node.parent = None
                node.left = node
                node.right = node
                
                if self.min_node is None:
                    self.min_node = node
                    self.num_trees = 1
                else:
                    # Add to root list
                    node.left = self.min_node
                    node.right = self.min_node.right
                    self.min_node.right.left = node
                    self.min_node.right = node
                    self.num_trees += 1
                    
                    if node.key < self.min_node.key:
                        self.min_node = node
        
        self.max_trees = max(self.max_trees, self.num_trees)

    def extract_min(self):
        start = time.perf_counter()
        min_node = self.min_node
        
        if min_node is not None:
            # Add all children to root list
            if min_node.child is not None:
                # Collect children
                children = []
                child = min_node.child
                while True:
                    children.append(child)
                    child = child.right
                    if child == min_node.child:
                        break
                
                # Add each child to root list
                for child in children:
                    child.parent = None
                    child.left = self.min_node
                    child.right = self.min_node.right
                    self.min_node.right.left = child
                    self.min_node.right = child
                    self.num_trees += 1
            
            # Remove min_node from root list
            self._remove_from_root_list(min_node)
            
            # If heap is now empty
            if min_node == min_node.right and min_node.child is None:
                self.min_node = None
                self.num_trees = 0
            else:
                # Set min to arbitrary root and consolidate
                if self.min_node is None:
                    self.min_node = min_node.right
                self._consolidate()
            
            self.num_nodes -= 1
        
        self.extract_min_time += time.perf_counter() - start
        self.extract_min_count += 1
        return min_node

    def _cut(self, node, parent):
        """Cut node from parent and add to root list."""
        # Remove node from parent's child list
        if node == node.right:
            parent.child = None
        else:
            node.left.right = node.right
            node.right.left = node.left
            if node == parent.child:
                parent.child = node.right
        
        parent.degree -= 1
        
        # Add node to root list
        node.left = self.min_node
        node.right = self.min_node.right
        self.min_node.right.left = node
        self.min_node.right = node
        self.num_trees += 1
        
        node.parent = None
        node.mark = False
        
        self.max_trees = max(self.max_trees, self.num_trees)

    def _cascading_cut(self, node):
        """Perform cascading cut operation."""
        parent = node.parent
        if parent is not None:
            if not node.mark:
                node.mark = True
            else:
                self._cut(node, parent)
                self._cascading_cut(parent)
                self.cascading_cuts += 1

    def decrease_key(self, node, new_key):
        start = time.perf_counter()
        
        if new_key > node.key:
            self.decrease_key_time += time.perf_counter() - start
            self.decrease_key_count += 1
            return node
        
        node.key = new_key
        parent = node.parent
        
        if parent is not None and node.key < parent.key:
            self._cut(node, parent)
            self._cascading_cut(parent)
        
        if node.key < self.min_node.key:
            self.min_node = node
        
        self.decrease_key_time += time.perf_counter() - start
        self.decrease_key_count += 1
        return node

    def is_empty(self):
        return self.min_node is None

    def get_height(self):
        """Calculate height efficiently - only call once at end."""
        if self.min_node is None:
            return 0
        
        max_height = 0
        visited = set()
        queue = []
        
        # Start with all root nodes
        root = self.min_node
        safety = 0
        while safety < 10000:
            safety += 1
            if id(root) not in visited:
                visited.add(id(root))
                queue.append((root, 1))
            root = root.right
            if root == self.min_node:
                break
        
        # BFS traversal
        iteration = 0
        while queue and iteration < 100000:
            iteration += 1
            node, height = queue.pop(0)
            
            if node is None:
                continue
            
            max_height = max(max_height, height)
            
            # Add children
            if node.child is not None:
                child = node.child
                child_safety = 0
                while child_safety < 1000:
                    child_safety += 1
                    child_id = id(child)
                    if child_id not in visited:
                        visited.add(child_id)
                        queue.append((child, height + 1))
                    child = child.right
                    if child == node.child:
                        break
        
        return max_height

    def get_stats(self):
        # Calculate height if not already set
        if not hasattr(self, 'max_height') or self.max_height == 0:
            self.max_height = self.get_height()
        
        return {
            'height': self.max_height,
            'num_trees': self.max_trees,
            'cascading_cuts': self.cascading_cuts,
            'insert_time': self.insert_time,
            'extract_min_time': self.extract_min_time,
            'decrease_key_time': self.decrease_key_time,
            'insert_count': self.insert_count,
            'extract_min_count': self.extract_min_count,
            'decrease_key_count': self.decrease_key_count
        }



    def get_snapshot(self):
        return {
            'type': 'fibonacci',
            'heap_ref': self,
            'min_node': self.min_node,
            'num_nodes': self.num_nodes,
            'num_trees': self.num_trees
        }

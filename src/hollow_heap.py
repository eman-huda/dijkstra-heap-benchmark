# hollow_heap.py
import time

class HollowHeapNode:
    def __init__(self, key, value):
        self.key = key
        self.item = value
        self.id = 0  # Will be set when added to heap
        self.children = None  # First child
        self.next = None      # Next sibling
        self.second_parent = None  # For hollow nodes
        self.rank = 0
        self.hollow = False
        self.value=value

class HollowHeap:
    def __init__(self):
        self.root = None
        self.nodes = []
        self.nodes_used = 0
        
        # Rank mapping (like C++ rankmap)
        self.rankmap = {}
        self.max_rank = 0
        
        # To delete list (like C++ to_delete)
        self.to_delete = []
        self.to_delete_index = 0
        self.to_delete_used = 0
        
        # Timing and stats
        self.insert_time = 0
        self.extract_min_time = 0
        self.decrease_key_time = 0
        self.insert_count = 0
        self.extract_min_count = 0
        self.decrease_key_count = 0
        self.links = 0
        self.eqlinks = 0
        self.ranked = 0

    def _make_new_node(self, key, value):
        """Create new node like C++ make_new_node"""
        node = HollowHeapNode(key, value)
        self.nodes_used += 1
        node.id = self.nodes_used
        node.children = None
        node.next = None
        node.second_parent = None
        node.rank = 0
        node.hollow = False
        
        # Store in nodes list
        if len(self.nodes) < self.nodes_used:
            self.nodes.append(node)
        else:
            self.nodes[self.nodes_used - 1] = node
        return node

    def insert(self, key, value):
        """Like C++ push"""
        start = time.perf_counter()
        self.insert_count += 1
        
        new_node = self._make_new_node(key, value)
        
        if self.root is None:
            self.root = new_node
        else:
            self.root = self._link(self.root, new_node)
        
        self.insert_time += time.perf_counter() - start
        return new_node

    def find_min(self):
        """Like C++ find_min"""
        return self.root.item if self.root else None

    def _link(self, u, v):
        """Core linking function - exactly like C++ link"""
        self.links += 1
        
        # Determine parent and child based on key
        if u.key < v.key:
            parent, child = u, v
        elif v.key < u.key:
            parent, child = v, u
        else:
            # Equal keys - use rank to break tie
            self.eqlinks += 1
            if u.rank < v.rank:
                parent, child = u, v
            else:
                parent, child = v, u
        
        # Link child to parent
        child.next = parent.children
        parent.children = child
        return parent

    def decrease_key(self, node, new_key):
        """Like C++ decrease_key"""
        start = time.perf_counter()
        self.decrease_key_count += 1
        
        # If node is root, just update key
        if node == self.root:
            node.key = new_key
            self.decrease_key_time += time.perf_counter() - start
            return node
        
        # Create new node with decreased key
        new_node = self._make_new_node(new_key, node.item)
        
        # Set rank (like C++: rank-2 if >2, else 0)
        if node.rank > 2:
            new_node.rank = node.rank - 2
        else:
            new_node.rank = 0
        
        # Mark old node as hollow
        node.hollow = True
        
        # Link new node into structure
        old_root = self.root
        self.root = self._link(self.root, new_node)
        
        # If root didn't change, set second parent relationship
        if self.root == old_root:
            new_node.children = node
            node.second_parent = new_node
        
        self.decrease_key_time += time.perf_counter() - start
        return new_node

    def extract_min(self):
        """Like C++ delete_min - this was the main issue!"""
        start = time.perf_counter()
        self.extract_min_count += 1
        
        if self.root is None:
            self.extract_min_time += time.perf_counter() - start
            return None
        
        # Initialize to_delete list
        self.to_delete = []
        self.to_delete_index = 0
        self.to_delete_used = 0
        self.to_delete.append(self.root)
        self.to_delete_used = 1
        
        max_rank = -1
        
        # Process nodes to delete (like C++ outer loop)
        while self.to_delete_index < self.to_delete_used:
            parent = self.to_delete[self.to_delete_index]
            self.to_delete_index += 1
            
            # Process children of current node
            cur = parent.children
            while cur:
                next_cur = cur.next
                
                if not cur.hollow:
                    # Non-hollow child: consolidate by rank (like C++ rankmap)
                    while cur.rank in self.rankmap and self.rankmap[cur.rank]:
                        other = self.rankmap[cur.rank]
                        self.rankmap[cur.rank] = None
                        self.ranked += 1
                        cur = self._link(cur, other)
                        cur.rank += 1
                    
                    # Add to rankmap
                    self.rankmap[cur.rank] = cur
                    if max_rank < cur.rank:
                        max_rank = cur.rank
                else:
                    # Hollow child processing (like C++ hollow logic)
                    if cur.second_parent is None:
                        # Add to to_delete if no second parent
                        if self.to_delete_used >= len(self.to_delete):
                            self.to_delete.append(cur)
                            self.to_delete_used += 1
                        else:
                            self.to_delete[self.to_delete_used] = cur
                            self.to_delete_used += 1
                    else:
                        if cur.second_parent == parent:
                            # Break second parent link
                            cur.second_parent = None
                            break
                        else:
                            # Remove from structure
                            cur.second_parent = None
                            cur.next = None
                
                cur = next_cur
        
        # Rebuild root from rankmap (like C++ final consolidation)
        if max_rank < 0:
            self.root = None
            self.extract_min_time += time.perf_counter() - start
            return None
        
        # Start with highest rank
        self.root = self.rankmap[max_rank]
        self.rankmap[max_rank] = None
        
        # Link remaining ranks
        for r in range(max_rank - 1, -1, -1):
            if r in self.rankmap and self.rankmap[r]:
                self.root = self._link(self.root, self.rankmap[r])
                self.rankmap[r] = None
        
        # Return the extracted min node
        min_node = self.to_delete[0]
        min_node.children = None  # Clean up
        min_node.next = None
        self.extract_min_time += time.perf_counter() - start
        return min_node

    def is_empty(self):
        """Check if heap is empty"""
        return self.root is None

    def get_height(self):
        """Approximate height for stats"""
        if not self.root:
            return 0
        return self.root.rank + 1

    def get_stats(self):
        """Get performance statistics"""
        return {
            'height': self.get_height(),
            'num_trees': 1 if self.root else 0,
            'insert_time': self.insert_time,
            'extract_min_time': self.extract_min_time,
            'decrease_key_time': self.decrease_key_time,
            'insert_count': self.insert_count,
            'extract_min_count': self.extract_min_count,
            'decrease_key_count': self.decrease_key_count,
            'links': self.links,
            'eqlinks': self.eqlinks,
            'ranked': self.ranked
        }

    def get_snapshot(self):
        """For visualization - matches your existing format"""
        return {
            'type': 'hollow',
            'heap_ref': self,
            'min_node': self.root,
            'num_nodes': self.nodes_used,
            'num_trees': 1 if self.root else 0,
            'max_rank': self.max_rank
        }

    def _validate_structure(self):
        """Debug method to check heap validity"""
        if not self.root:
            return True
        
        visited = set()
        def validate(node):
            if not node or id(node) in visited:
                return True
            visited.add(id(node))
            
            # Check heap property for non-hollow nodes
            if not node.hollow:
                child = node.children
                while child:
                    if not child.hollow and child.key >= node.key:
                        print(f"Heap violation: {node.key} >= {child.key}")
                        return False
                    child = child.next
            
            # Recurse on children
            child = node.children
            while child:
                if not validate(child):
                    return False
                child = child.next
            
            return True
        
        return validate(self.root)

import plotly.graph_objects as go
import networkx as nx
from collections import deque

class HeapVisualizer:
    """Visualize heap structure as a tree."""
    
    @staticmethod
    def visualize_binary_heap(heap, max_nodes=50):
        """Visualize Binary Heap array as a tree."""
        if heap.size == 0:
            return None
        
        # Limit visualization for large heaps
        display_size = min(heap.size, max_nodes)
        
        G = nx.Graph()
        pos = {}
        labels = {}
        node_colors = []
        
        # Add nodes and edges
        for i in range(display_size):
            node = heap.heap[i]
            labels[i] = f"{node.key}\n(v:{node.value})"
            
            # Position: level-based layout
            level = int(i.bit_length()) - 1 if i > 0 else 0
            position_in_level = i - (2**level - 1) if level > 0 else 0
            max_in_level = 2**level
            
            x = (position_in_level - max_in_level/2) * (10 / (level + 1))
            y = -level * 2
            pos[i] = (x, y)
            
            # Color: root is special
            if i == 0:
                node_colors.append('#667eea')  # Root - blue
            else:
                node_colors.append('#f093fb')  # Others - pink
            
            # Add edge to parent
            if i > 0:
                parent = (i - 1) // 2
                G.add_edge(parent, i)
        
        return HeapVisualizer._create_plotly_tree(G, pos, labels, node_colors, 
                                                   f"Binary Heap (showing {display_size}/{heap.size} nodes)")
    
    @staticmethod
    def visualize_fibonacci_heap(heap, max_nodes=50):
        """Visualize Fibonacci Heap forest structure."""
        if heap.min_node is None:
            return None
        
        G = nx.DiGraph()
        pos = {}
        labels = {}
        node_colors = []
        node_counter = [0]
        
        def add_tree(root, x_offset=0, y=0, width=10):
            """Recursively add nodes from a tree."""
            if node_counter[0] >= max_nodes:
                return
            
            node_id = id(root)
            node_counter[0] += 1
            
            # Add node
            key_display = f"{root.key:.1f}" if isinstance(root.key, float) else str(root.key)
            mark = "🔴" if root.mark else ""
            labels[node_id] = f"{key_display}{mark}\n(d:{root.degree})"
            pos[node_id] = (x_offset, y)
            
            # Color
            if root == heap.min_node:
                node_colors.append('#FFD700')  # Gold for min
            elif root.mark:
                node_colors.append('#FF6B6B')  # Red for marked
            else:
                node_colors.append('#667eea')  # Blue
            
            G.add_node(node_id)
            
            # Add children
            if root.child:
                child = root.child
                num_children = root.degree
                child_width = width / max(num_children, 1)
                child_x = x_offset - width/2
                
                visited_children = set()
                current_child = child
                child_index = 0
                
                while current_child and id(current_child) not in visited_children:
                    if node_counter[0] >= max_nodes:
                        break
                    
                    visited_children.add(id(current_child))
                    child_x_pos = child_x + child_index * child_width
                    add_tree(current_child, child_x_pos, y - 2, child_width * 0.8)
                    
                    # Add edge
                    G.add_edge(node_id, id(current_child))
                    
                    current_child = current_child.right
                    child_index += 1
                    
                    if current_child == child:
                        break
        
        # Add all root trees
        if heap.min_node:
            root = heap.min_node
            visited_roots = set()
            x_position = 0
            
            current = root
            while current and id(current) not in visited_roots:
                if node_counter[0] >= max_nodes:
                    break
                
                visited_roots.add(id(current))
                add_tree(current, x_position, 0, 10)
                x_position += 15
                
                current = current.right
                if current == root:
                    break
        
        title = f"Fibonacci Heap - {heap.num_trees} trees, {heap.num_nodes} nodes (showing {min(node_counter[0], max_nodes)})"
        return HeapVisualizer._create_plotly_tree(G, pos, labels, node_colors, title)
    
    @staticmethod
    def visualize_hollow_heap(heap, max_nodes=50):
        """Visualize Hollow Heap structure."""
        if heap.min_node is None:
            return None
        
        # For array-based hollow heap (your simplified version)
        if hasattr(heap, 'heap') and isinstance(heap.heap, list):
            return HeapVisualizer._visualize_hollow_heap_array(heap, max_nodes)
        
        # For tree-based hollow heap
        return HeapVisualizer._visualize_hollow_heap_tree(heap, max_nodes)
    
    @staticmethod
    def _visualize_hollow_heap_array(heap, max_nodes):
        """Visualize array-based hollow heap."""
        if not heap.heap:
            return None
        
        display_size = min(len(heap.heap), max_nodes)
        
        G = nx.Graph()
        pos = {}
        labels = {}
        node_colors = []
        
        for i in range(display_size):
            key, value, node = heap.heap[i]
            
            if node.hollow:
                labels[i] = f"HOLLOW\n{key}"
                node_colors.append('#cccccc')  # Gray for hollow
            else:
                labels[i] = f"{key}\n(v:{value})"
                node_colors.append('#764ba2')  # Purple
            
            # Binary heap layout
            level = int(i.bit_length()) - 1 if i > 0 else 0
            position_in_level = i - (2**level - 1) if level > 0 else 0
            max_in_level = 2**level
            
            x = (position_in_level - max_in_level/2) * (10 / (level + 1))
            y = -level * 2
            pos[i] = (x, y)
            
            # Add edge to parent
            if i > 0:
                parent = (i - 1) // 2
                G.add_edge(parent, i)
        
        return HeapVisualizer._create_plotly_tree(G, pos, labels, node_colors,
                                                   f"Hollow Heap (showing {display_size} nodes)")
    
    @staticmethod
    def _visualize_hollow_heap_tree(heap, max_nodes):
        """Visualize tree-based hollow heap."""
        # Similar to Fibonacci but mark hollow nodes
        # Implementation similar to Fibonacci visualization
        return None
    
    @staticmethod
    def _create_plotly_tree(G, pos, labels, node_colors, title):
        """Create Plotly figure from networkx graph."""
        
        # Create edges
        edge_x = []
        edge_y = []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Create nodes
        node_x = []
        node_y = []
        node_text = []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(labels[node])
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=node_text,
            textposition="middle center",
            textfont=dict(size=10, color='white'),
            marker=dict(
                size=40,
                color=node_colors,
                line=dict(width=2, color='white')
            )
        )
        
        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title=title,
                           titlefont_size=16,
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20, l=5, r=5, t=40),
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           height=500,
                           plot_bgcolor='rgba(0,0,0,0)',
                           paper_bgcolor='rgba(0,0,0,0)'
                       ))
        
        return fig

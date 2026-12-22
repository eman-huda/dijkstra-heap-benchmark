import random

class Graph:
    def __init__(self, num_vertices):
        self.num_vertices = num_vertices
        self.adj_list = {i: [] for i in range(num_vertices)}
        self.edges = []
    
    def add_edge(self, u, v, weight):
        self.adj_list[u].append((v, weight))
        self.edges.append((u, v, weight))
    
    def get_neighbors(self, vertex):
        return self.adj_list.get(vertex, [])
    
    @staticmethod
    def load_from_file(filename):
        """Load graph from standard format files."""
        with open(filename, 'r') as f:
            lines = f.readlines()
        
        data_lines = [line.strip() for line in lines if line.strip() and not line.startswith('#')]
        
        if not data_lines:
            raise ValueError("No data found in file")
        
        first_parts = data_lines[0].split()
        
        if len(first_parts) == 2:
            # Format: num_vertices num_edges
            num_vertices, num_edges = map(int, first_parts)
            graph = Graph(num_vertices)
            
            for i in range(1, min(len(data_lines), num_edges + 1)):
                parts = data_lines[i].split()
                if len(parts) >= 3:
                    u, v, weight = int(parts[0]), int(parts[1]), float(parts[2])
                    graph.add_edge(u, v, weight)
        
        elif len(first_parts) == 3:
            # Format: u v weight (no header)
            max_vertex = 0
            edge_data = []
            
            for line in data_lines:
                parts = line.split()
                if len(parts) >= 3:
                    u, v, weight = int(parts[0]), int(parts[1]), float(parts[2])
                    max_vertex = max(max_vertex, u, v)
                    edge_data.append((u, v, weight))
            
            num_vertices = max_vertex + 1
            graph = Graph(num_vertices)
            
            for u, v, weight in edge_data:
                graph.add_edge(u, v, weight)
        
        else:
            raise ValueError("Unsupported file format")
        
        return graph
    
    @staticmethod
    def load_road_network(filename, max_edges=None):
        """
        Load large road network dataset with optional edge limit.
        Handles files with # comments at the beginning.
        
        Args:
            filename: Path to road network file
            max_edges: Maximum number of edges to load (None = load all)
        
        Returns:
            Graph object
        """
        print(f"Loading road network from {filename}...")
        
        edges_data = []
        max_vertex = 0
        
        with open(filename, 'r') as f:
            for line in f:
                # Skip comment lines and empty lines
                if line.startswith('#') or not line.strip():
                    continue
                
                # Parse edge data: u v weight
                parts = line.strip().split()
                if len(parts) >= 3:
                    try:
                        u = int(parts[0])
                        v = int(parts[1])
                        weight = float(parts[2])
                        
                        max_vertex = max(max_vertex, u, v)
                        edges_data.append((u, v, weight))
                        
                        # Stop if we've reached the edge limit
                        if max_edges and len(edges_data) >= max_edges:
                            break
                            
                    except (ValueError, IndexError):
                        # Skip lines that can't be parsed as numbers
                        continue
        
        if not edges_data:
            raise ValueError("No valid edge data found in file")
        
        num_vertices = max_vertex + 1
        print(f"Creating graph with {num_vertices} vertices and {len(edges_data)} edges...")
        
        graph = Graph(num_vertices)
        
        for u, v, weight in edges_data:
            graph.add_edge(u, v, weight)
        
        print(f"✓ Graph loaded successfully!")
        return graph
    
    @staticmethod
    def generate_random_graph(num_vertices, density=0.3, max_weight=100):
        """Generate random graph for testing."""
        graph = Graph(num_vertices)
        num_edges = int(num_vertices * (num_vertices - 1) * density / 2)
        
        edges_added = 0
        attempts = 0
        max_attempts = num_edges * 10
        
        while edges_added < num_edges and attempts < max_attempts:
            u = random.randint(0, num_vertices - 1)
            v = random.randint(0, num_vertices - 1)
            
            if u != v:
                exists = any(neighbor[0] == v for neighbor in graph.adj_list[u])
                if not exists:
                    weight = random.randint(1, max_weight)
                    graph.add_edge(u, v, weight)
                    graph.add_edge(v, u, weight)  # Undirected
                    edges_added += 1
            
            attempts += 1
        
        return graph
    
    def save_to_file(self, filename):
        """Save graph to file."""
        with open(filename, 'w') as f:
            f.write(f"{self.num_vertices} {len(self.edges)}\n")
            for u, v, weight in self.edges:
                f.write(f"{u} {v} {weight}\n")
    
    def get_subgraph(self, num_vertices_limit):
        """
        Extract a subgraph with limited vertices for faster testing.
        
        Args:
            num_vertices_limit: Maximum number of vertices
        
        Returns:
            New Graph object with only the first num_vertices_limit vertices
        """
        if num_vertices_limit >= self.num_vertices:
            return self
        
        subgraph = Graph(num_vertices_limit)
        
        for u in range(num_vertices_limit):
            for v, weight in self.get_neighbors(u):
                if v < num_vertices_limit:
                    subgraph.add_edge(u, v, weight)
        
        return subgraph

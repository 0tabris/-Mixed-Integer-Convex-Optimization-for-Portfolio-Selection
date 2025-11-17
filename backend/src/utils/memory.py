"""
Memory management utilities for large-scale optimization.
"""
import sys
import gc
import psutil
import os
from typing import Dict, List, Optional, Any
import weakref
from collections import deque


class MemoryManager:
    """
    Manages memory for large-scale optimization.
    """
    
    def __init__(self, max_memory_mb: Optional[float] = None):
        """
        Initialize memory manager.
        
        Args:
            max_memory_mb: Maximum memory usage in MB (None for no limit)
        """
        self.max_memory_mb = max_memory_mb
        self.process = psutil.Process(os.getpid())
    
    def get_memory_usage(self) -> Dict[str, float]:
        """
        Get current memory usage.
        
        Returns:
            Dictionary with memory statistics (MB)
        """
        mem_info = self.process.memory_info()
        return {
            'rss': mem_info.rss / (1024 * 1024),  # Resident Set Size
            'vms': mem_info.vms / (1024 * 1024),  # Virtual Memory Size
            'percent': self.process.memory_percent()
        }
    
    def check_memory_limit(self) -> Tuple[bool, float]:
        """
        Check if memory limit is exceeded.
        
        Returns:
            Tuple of (is_exceeded, current_usage_mb)
        """
        usage = self.get_memory_usage()
        current_mb = usage['rss']
        
        if self.max_memory_mb is None:
            return False, current_mb
        
        is_exceeded = current_mb > self.max_memory_mb
        return is_exceeded, current_mb
    
    def force_garbage_collection(self):
        """Force garbage collection."""
        gc.collect()
    
    def cleanup_old_nodes(self, node_storage: Dict, max_nodes: int = 1000):
        """
        Clean up old nodes from storage.
        
        Args:
            node_storage: Dictionary storing nodes
            max_nodes: Maximum number of nodes to keep
        """
        if len(node_storage) <= max_nodes:
            return
        
        # Remove oldest nodes (simple FIFO)
        # In practice, would use more sophisticated eviction
        keys_to_remove = list(node_storage.keys())[:-max_nodes]
        for key in keys_to_remove:
            node_storage.pop(key, None)
        
        # Force garbage collection
        self.force_garbage_collection()


class NodeStorage:
    """
    Efficient storage for B&B nodes.
    """
    
    def __init__(self, max_size: int = 10000):
        """
        Initialize node storage.
        
        Args:
            max_size: Maximum number of nodes to store
        """
        self.max_size = max_size
        self.nodes: Dict[int, Any] = {}
        self.access_order = deque()
    
    def store(self, node_id: int, node: Any):
        """
        Store a node.
        
        Args:
            node_id: Node identifier
            node: Node object
        """
        # Remove if exists
        if node_id in self.nodes:
            self.access_order.remove(node_id)
        
        # Add new node
        self.nodes[node_id] = node
        self.access_order.append(node_id)
        
        # Evict if over limit
        if len(self.nodes) > self.max_size:
            oldest_id = self.access_order.popleft()
            self.nodes.pop(oldest_id, None)
    
    def get(self, node_id: int) -> Optional[Any]:
        """
        Get a node.
        
        Args:
            node_id: Node identifier
            
        Returns:
            Node or None
        """
        if node_id in self.nodes:
            # Update access order
            if node_id in self.access_order:
                self.access_order.remove(node_id)
            self.access_order.append(node_id)
            return self.nodes[node_id]
        return None
    
    def remove(self, node_id: int):
        """
        Remove a node.
        
        Args:
            node_id: Node identifier
        """
        self.nodes.pop(node_id, None)
        if node_id in self.access_order:
            self.access_order.remove(node_id)
    
    def clear(self):
        """Clear all nodes."""
        self.nodes.clear()
        self.access_order.clear()
    
    def size(self) -> int:
        """Get number of stored nodes."""
        return len(self.nodes)


class MemoryProfiler:
    """
    Memory profiling utilities.
    """
    
    def __init__(self):
        """Initialize memory profiler."""
        self.process = psutil.Process(os.getpid())
        self.snapshots: List[Dict[str, float]] = []
    
    def take_snapshot(self, label: str = "") -> Dict[str, float]:
        """
        Take memory snapshot.
        
        Args:
            label: Optional label for snapshot
            
        Returns:
            Memory snapshot
        """
        mem_info = self.process.memory_info()
        snapshot = {
            'label': label,
            'rss_mb': mem_info.rss / (1024 * 1024),
            'vms_mb': mem_info.vms / (1024 * 1024),
            'percent': self.process.memory_percent()
        }
        self.snapshots.append(snapshot)
        return snapshot
    
    def get_snapshot_diff(self, snapshot1: Dict, snapshot2: Dict) -> Dict[str, float]:
        """
        Get difference between two snapshots.
        
        Args:
            snapshot1: First snapshot
            snapshot2: Second snapshot
            
        Returns:
            Difference dictionary
        """
        return {
            'rss_diff_mb': snapshot2['rss_mb'] - snapshot1['rss_mb'],
            'vms_diff_mb': snapshot2['vms_mb'] - snapshot1['vms_mb'],
            'percent_diff': snapshot2['percent'] - snapshot1['percent']
        }
    
    def get_all_snapshots(self) -> List[Dict[str, float]]:
        """Get all snapshots."""
        return self.snapshots.copy()
    
    def clear_snapshots(self):
        """Clear all snapshots."""
        self.snapshots.clear()




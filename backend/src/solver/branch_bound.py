"""
Branch-and-bound framework for mixed-integer portfolio optimization.
"""
import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import heapq
import time
from backend.src.solver.relaxation import ConvexRelaxation
from backend.src.solver.subproblem import QPSubproblemSolver


class NodeStatus(Enum):
    """Status of a B&B node."""
    UNPROCESSED = "unprocessed"
    PROCESSING = "processing"
    PRUNED = "pruned"
    FEASIBLE = "feasible"
    INFEASIBLE = "infeasible"


@dataclass
class BBNode:
    """
    Node in branch-and-bound tree.
    """
    node_id: int
    level: int
    lower_bound: float
    upper_bound: Optional[float] = None
    status: NodeStatus = NodeStatus.UNPROCESSED
    fixed_vars: Dict[int, int] = field(default_factory=dict)  # var_index -> value
    solution: Optional[np.ndarray] = None
    relaxation_result: Optional[Dict] = None
    parent_id: Optional[int] = None
    children: List[int] = field(default_factory=list)
    
    def __lt__(self, other):
        """For priority queue ordering (best-bound first)."""
        return self.lower_bound < other.lower_bound


class BranchAndBound:
    """
    Branch-and-bound solver for mixed-integer portfolio optimization.
    """
    
    def __init__(self, problem_data: Dict, solver_config: Dict = None):
        """
        Initialize branch-and-bound solver.
        
        Args:
            problem_data: Problem data dictionary
            solver_config: Solver configuration
        """
        self.problem_data = problem_data
        self.config = solver_config or {}
        
        # Solver components
        self.relaxation = ConvexRelaxation(problem_data)
        self.qp_solver = QPSubproblemSolver(
            problem_data.get('covariance'),
            use_sparse=self.config.get('use_sparse', False)
        )
        
        # B&B state
        self.nodes: Dict[int, BBNode] = {}
        self.node_queue = []  # Priority queue
        self.node_counter = 0
        self.incumbent_solution = None
        self.incumbent_value = float('inf')
        self.best_bound = float('inf')
        
        # Statistics
        self.stats = {
            'nodes_explored': 0,
            'nodes_pruned': 0,
            'nodes_created': 0,
            'cuts_added': 0,
            'time_elapsed': 0.0
        }
        
        # Branching configuration
        self.branching_rule = self.config.get('branching_rule', 'most_fractional')
        self.node_selection = self.config.get('node_selection', 'best_bound')
        self.pseudo_costs = {}  # Track branching effectiveness
        
    def create_root_node(self) -> BBNode:
        """Create root node of B&B tree."""
        root = BBNode(
            node_id=0,
            level=0,
            lower_bound=-float('inf'),
            fixed_vars={}
        )
        self.nodes[0] = root
        self.node_counter = 1
        heapq.heappush(self.node_queue, (root.lower_bound, root.node_id))
        return root
    
    def select_branching_variable(self, z_solution: np.ndarray) -> Optional[int]:
        """
        Select variable to branch on.
        
        Args:
            z_solution: Current solution of selection variables
            
        Returns:
            Index of variable to branch on, or None
        """
        if self.branching_rule == 'most_fractional':
            # Branch on variable closest to 0.5
            fractional = np.abs(z_solution - 0.5)
            candidates = np.where((z_solution > 1e-6) & (z_solution < 1 - 1e-6))[0]
            
            if len(candidates) == 0:
                return None
            
            most_fractional = candidates[np.argmin(fractional[candidates])]
            return int(most_fractional)
        
        elif self.branching_rule == 'strong_branching':
            # Evaluate multiple candidates
            candidates = np.where((z_solution > 1e-6) & (z_solution < 1 - 1e-6))[0]
            
            if len(candidates) == 0:
                return None
            
            # Limit to top candidates for efficiency
            top_candidates = candidates[:min(5, len(candidates))]
            best_candidate = None
            best_score = -float('inf')
            
            for candidate in top_candidates:
                # Evaluate branching on this variable
                score = self._evaluate_branching(candidate, z_solution)
                if score > best_score:
                    best_score = score
                    best_candidate = candidate
            
            return int(best_candidate) if best_candidate is not None else None
        
        elif self.branching_rule == 'pseudo_cost':
            # Use pseudo-costs to guide branching
            candidates = np.where((z_solution > 1e-6) & (z_solution < 1 - 1e-6))[0]
            
            if len(candidates) == 0:
                return None
            
            # Select based on pseudo-costs
            best_candidate = None
            best_score = -float('inf')
            
            for candidate in candidates:
                score = self.pseudo_costs.get(candidate, 0.0)
                if score > best_score:
                    best_score = score
                    best_candidate = candidate
            
            return int(best_candidate) if best_candidate is not None else None
        
        return None
    
    def _evaluate_branching(self, var_index: int, z_solution: np.ndarray) -> float:
        """
        Evaluate branching on a variable (for strong branching).
        
        Args:
            var_index: Variable index to evaluate
            z_solution: Current solution
            
        Returns:
            Score for branching on this variable
        """
        # Simple scoring: prefer variables closer to 0.5
        distance_from_half = abs(z_solution[var_index] - 0.5)
        return 1.0 / (distance_from_half + 1e-6)
    
    def branch(self, node: BBNode, var_index: int) -> Tuple[BBNode, BBNode]:
        """
        Create two child nodes by branching on a variable.
        
        Args:
            node: Parent node
            var_index: Variable index to branch on
            
        Returns:
            Tuple of (child_node_0, child_node_1)
        """
        # Create child nodes
        child0_fixed = node.fixed_vars.copy()
        child0_fixed[var_index] = 0
        
        child1_fixed = node.fixed_vars.copy()
        child1_fixed[var_index] = 1
        
        child0 = BBNode(
            node_id=self.node_counter,
            level=node.level + 1,
            lower_bound=-float('inf'),
            fixed_vars=child0_fixed,
            parent_id=node.node_id
        )
        
        child1 = BBNode(
            node_id=self.node_counter + 1,
            level=node.level + 1,
            lower_bound=-float('inf'),
            fixed_vars=child1_fixed,
            parent_id=node.node_id
        )
        
        self.node_counter += 2
        self.nodes[child0.node_id] = child0
        self.nodes[child1.node_id] = child1
        node.children = [child0.node_id, child1.node_id]
        
        # Update pseudo-costs
        if node.relaxation_result:
            parent_obj = node.relaxation_result.get('objective_value', float('inf'))
            # Store for later update when children are processed
            self.pseudo_costs[var_index] = self.pseudo_costs.get(var_index, 0.0)
        
        return child0, child1
    
    def process_node(self, node: BBNode) -> Dict:
        """
        Process a node: solve relaxation and check feasibility.
        
        Args:
            node: Node to process
            
        Returns:
            Processing result dictionary
        """
        node.status = NodeStatus.PROCESSING
        
        # Apply fixed variable constraints
        binary_vars = list(node.fixed_vars.keys())
        
        # Solve relaxation
        relaxation_result = self.relaxation.solve_relaxation(binary_vars)
        
        if relaxation_result['status'] != 'optimal':
            node.status = NodeStatus.INFEASIBLE
            return {'status': 'infeasible'}
        
        # Update node
        node.lower_bound = relaxation_result['objective_value']
        node.relaxation_result = relaxation_result
        node.solution = relaxation_result.get('weights')
        
        # Check if solution is integer feasible
        z_sol = relaxation_result.get('selection', np.array([]))
        if len(z_sol) > 0:
            is_integer = np.allclose(z_sol, np.round(z_sol), atol=1e-6)
            
            if is_integer:
                # Integer feasible solution
                node.status = NodeStatus.FEASIBLE
                node.upper_bound = relaxation_result['objective_value']
                
                # Update incumbent if better
                if relaxation_result['objective_value'] < self.incumbent_value:
                    self.incumbent_value = relaxation_result['objective_value']
                    self.incumbent_solution = relaxation_result['weights'].copy()
                
                return {'status': 'feasible', 'solution': relaxation_result['weights']}
        
        # Update best bound
        if node.lower_bound < self.best_bound:
            self.best_bound = node.lower_bound
        
        return {'status': 'fractional', 'solution': relaxation_result}
    
    def should_prune(self, node: BBNode) -> bool:
        """
        Check if node should be pruned.
        
        Args:
            node: Node to check
            
        Returns:
            True if node should be pruned
        """
        # Prune if lower bound >= incumbent
        if node.lower_bound >= self.incumbent_value:
            return True
        
        # Prune if infeasible
        if node.status == NodeStatus.INFEASIBLE:
            return True
        
        return False
    
    def select_next_node(self) -> Optional[BBNode]:
        """
        Select next node to process.
        
        Returns:
            Next node to process, or None if queue is empty
        """
        if self.node_selection == 'best_bound':
            # Best-bound search
            while self.node_queue:
                _, node_id = heapq.heappop(self.node_queue)
                node = self.nodes.get(node_id)
                
                if node and node.status == NodeStatus.UNPROCESSED:
                    return node
            
            return None
        
        elif self.node_selection == 'depth_first':
            # Depth-first search (with backtracking)
            # Find deepest unprocessed node
            deepest_node = None
            max_level = -1
            
            for node in self.nodes.values():
                if node.status == NodeStatus.UNPROCESSED and node.level > max_level:
                    max_level = node.level
                    deepest_node = node
            
            return deepest_node
        
        return None
    
    def solve(self, time_limit: float = 3600.0, 
             node_limit: int = 10000) -> Dict:
        """
        Solve the mixed-integer optimization problem.
        
        Args:
            time_limit: Maximum time in seconds
            node_limit: Maximum number of nodes to explore
            
        Returns:
            Solution dictionary
        """
        start_time = time.time()
        
        # Create root node
        root = self.create_root_node()
        
        # Process root node
        result = self.process_node(root)
        
        if result['status'] == 'feasible':
            # Root node is integer feasible
            return {
                'status': 'optimal',
                'objective_value': self.incumbent_value,
                'solution': self.incumbent_solution,
                'stats': self.stats
            }
        
        # Add root to queue if fractional
        if result['status'] == 'fractional':
            heapq.heappush(self.node_queue, (root.lower_bound, root.node_id))
        
        # Main B&B loop
        while (time.time() - start_time < time_limit and 
               self.stats['nodes_explored'] < node_limit):
            
            # Select next node
            node = self.select_next_node()
            
            if node is None:
                break
            
            # Process node
            result = self.process_node(node)
            self.stats['nodes_explored'] += 1
            
            # Check if should prune
            if self.should_prune(node):
                node.status = NodeStatus.PRUNED
                self.stats['nodes_pruned'] += 1
                continue
            
            # Branch if fractional
            if result['status'] == 'fractional':
                z_sol = result['solution'].get('selection', np.array([]))
                if len(z_sol) > 0:
                    branch_var = self.select_branching_variable(z_sol)
                    
                    if branch_var is not None:
                        child0, child1 = self.branch(node, branch_var)
                        
                        # Add children to queue
                        heapq.heappush(self.node_queue, (child0.lower_bound, child0.node_id))
                        heapq.heappush(self.node_queue, (child1.lower_bound, child1.node_id))
                        self.stats['nodes_created'] += 2
            
            # Check optimality
            if self.best_bound >= self.incumbent_value - 1e-6:
                break
        
        self.stats['time_elapsed'] = time.time() - start_time
        
        # Determine final status
        if self.incumbent_solution is not None:
            gap = abs(self.incumbent_value - self.best_bound) / abs(self.incumbent_value) * 100
            status = 'optimal' if gap < 1e-3 else 'feasible'
        else:
            status = 'infeasible' if result['status'] == 'infeasible' else 'no_solution'
            gap = float('inf')
        
        return {
            'status': status,
            'objective_value': self.incumbent_value if self.incumbent_solution is not None else None,
            'solution': self.incumbent_solution,
            'best_bound': self.best_bound,
            'gap': gap,
            'stats': self.stats
        }




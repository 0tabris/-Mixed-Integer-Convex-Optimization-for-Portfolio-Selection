/**
 * TypeScript types for API requests and responses.
 */

export interface RiskModel {
  type: 'covariance' | 'factor';
  covariance?: number[][];
  factor?: number[][];
  diagonal?: number[];
}

export interface TransactionCostsConfig {
  fixed?: number | number[];
  proportional?: number | number[];
  initial_weights?: number[];
}

export interface SectorConfig {
  mapping: Record<string, number[]>;
  caps?: Record<string, number>;
  floors?: Record<string, number>;
}

export interface RegulatoryConfig {
  max_weight?: number;
  long_only: boolean;
  leverage_limit?: number;
  esg_scores?: number[];
  esg_threshold?: number;
}

export interface ConstraintsConfig {
  cardinality?: number;
  return_target?: number;
  big_m?: number;
  cost_multiplier?: number;
  transaction_costs?: TransactionCostsConfig;
  sector?: SectorConfig;
  regulatory?: RegulatoryConfig;
}

export interface PortfolioOptimizationRequest {
  expected_returns: number[];
  risk_model: RiskModel;
  constraints: ConstraintsConfig;
  solver_options?: Record<string, any>;
  use_heuristics?: boolean;
}

export type SolutionStatus = 'optimal' | 'feasible' | 'infeasible' | 'no_solution' | 'error' | 'processing';

export interface SolverStats {
  nodes_explored: number;
  nodes_pruned: number;
  nodes_created: number;
  time_elapsed: number;
  optimality_gap?: number;
}

export interface PortfolioSolution {
  status: SolutionStatus;
  objective_value?: number;
  weights?: number[];
  selection?: number[];
  stats?: SolverStats;
  error?: string;
}

export interface HeuristicSolution {
  method: string;
  objective_value: number;
  weights: number[];
  selection?: number[];
}

export interface PortfolioOptimizationResponse {
  job_id?: string;
  solution?: PortfolioSolution;
  heuristic_solution?: HeuristicSolution;
  all_heuristic_solutions?: Array<{ method: string; objective_value: number }>;
}

export interface JobStatus {
  job_id: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress?: number;
  message?: string;
}

export interface ErrorResponse {
  error: boolean;
  status_code: number;
  message: string;
  details?: Record<string, any>;
}




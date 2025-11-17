/**
 * Application constants.
 */

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const DEFAULT_SOLVER_OPTIONS = {
  branching_rule: 'most_fractional',
  node_selection: 'best_bound',
  time_limit: 3600,
  node_limit: 10000,
  use_sparse: true,
  optimality_tolerance: 1e-6,
};

export const RISK_MODEL_TYPES = ['covariance', 'factor'] as const;

export const FREQUENCIES = ['daily', 'weekly', 'monthly'] as const;




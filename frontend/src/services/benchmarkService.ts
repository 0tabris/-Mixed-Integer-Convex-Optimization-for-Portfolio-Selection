/**
 * Benchmarking service.
 */
import apiClient, { API_ENDPOINTS } from './api';

export interface BenchmarkRequest {
  problem_config: Record<string, any>;
  solvers?: string[];
}

export interface BenchmarkResult {
  benchmark_id: string;
  status: string;
  solvers: string[];
  results: Record<string, any>;
  summary: {
    best_solver: string;
    fastest: string;
    most_accurate: string;
  };
}

/**
 * Start benchmark comparison.
 */
export async function compareSolvers(
  request: BenchmarkRequest
): Promise<{ benchmark_id: string; status: string; message: string }> {
  const response = await apiClient.post<{
    benchmark_id: string;
    status: string;
    message: string;
  }>(API_ENDPOINTS.benchmark.compare, request);
  return response.data;
}

/**
 * Get benchmark results.
 */
export async function getBenchmarkResults(
  benchmarkId: string
): Promise<BenchmarkResult> {
  const response = await apiClient.get<BenchmarkResult>(
    API_ENDPOINTS.benchmark.results(benchmarkId)
  );
  return response.data;
}

/**
 * List all benchmarks.
 */
export async function getAllBenchmarks(): Promise<Array<{
  benchmark_id: string;
  status: string;
  solvers: string[];
}>> {
  const response = await apiClient.get<{
    benchmarks: Array<{
      benchmark_id: string;
      status: string;
      solvers: string[];
    }>;
  }>(API_ENDPOINTS.benchmark.allResults);
  return response.data.benchmarks;
}




/**
 * Market data service.
 */
import apiClient, { API_ENDPOINTS } from './api';

export interface Asset {
  id: number;
  ticker: string;
  name: string;
  sector: string;
}

export interface ReturnsData {
  dates: string[];
  returns: number[][];
  assets: string[];
  frequency: string;
}

export interface CovarianceData {
  covariance: number[][];
  assets: string[];
  method: string;
  lookback: number;
  type: string;
}

export interface FactorModelData {
  factor: number[][];
  diagonal: number[];
  assets: string[];
  n_factors: number;
  lookback: number;
  type: string;
}

/**
 * Get list of assets.
 */
export async function getAssets(
  universe?: string,
  limit: number = 100
): Promise<{ assets: Asset[]; count: number; universe: string }> {
  const response = await apiClient.get(API_ENDPOINTS.data.assets, {
    params: { universe, limit },
  });
  return response.data;
}

/**
 * Get historical returns.
 */
export async function getReturns(
  assets: string[],
  startDate?: string,
  endDate?: string,
  frequency: string = 'daily'
): Promise<ReturnsData> {
  const response = await apiClient.get(API_ENDPOINTS.data.returns, {
    params: {
      assets,
      start_date: startDate,
      end_date: endDate,
      frequency,
    },
  });
  return response.data;
}

/**
 * Get covariance matrix.
 */
export async function getCovariance(
  assets: string[],
  method: string = 'sample',
  lookback: number = 252
): Promise<CovarianceData> {
  const response = await apiClient.get(API_ENDPOINTS.data.covariance, {
    params: { assets, method, lookback },
  });
  return response.data;
}

/**
 * Get factor model.
 */
export async function getFactorModel(
  assets: string[],
  nFactors: number = 5,
  lookback: number = 252
): Promise<FactorModelData> {
  const response = await apiClient.get(API_ENDPOINTS.data.factorModel, {
    params: {
      assets,
      n_factors: nFactors,
      lookback,
    },
  });
  return response.data;
}

/**
 * Get expected returns.
 */
export async function getExpectedReturns(
  assets: string[],
  method: string = 'historical',
  lookback: number = 252
): Promise<{ expected_returns: number[]; assets: string[]; method: string; lookback: number }> {
  const response = await apiClient.get(API_ENDPOINTS.data.expectedReturns, {
    params: { assets, method, lookback },
  });
  return response.data;
}




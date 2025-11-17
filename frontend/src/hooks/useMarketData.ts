/**
 * Custom hook for market data.
 */
import { useState, useEffect, useCallback } from 'react';
import { useData } from '../context/DataContext';
import {
  getAssets,
  getReturns,
  getCovariance,
  getFactorModel,
  getExpectedReturns,
  type Asset,
} from '../services/dataService';

export function useMarketData() {
  const {
    assets,
    selectedAssets,
    returns,
    covariance,
    factorModel,
    expectedReturns,
    setAssets,
    setReturns,
    setCovariance,
    setFactorModel,
    setExpectedReturns,
    setLoading,
    setError,
  } = useData();

  const [isLoadingAssets, setIsLoadingAssets] = useState(false);

  const loadAssets = useCallback(
    async (universe?: string, limit: number = 100) => {
      setIsLoadingAssets(true);
      setLoading(true);
      setError(null);

      try {
        const data = await getAssets(universe, limit);
        setAssets(data.assets);
        return data.assets;
      } catch (err: any) {
        const errorMessage = err.response?.data?.detail || err.message || 'Failed to load assets';
        setError(errorMessage);
        throw err;
      } finally {
        setIsLoadingAssets(false);
        setLoading(false);
      }
    },
    [setAssets, setLoading, setError]
  );

  const loadReturns = useCallback(
    async (assets: string[], startDate?: string, endDate?: string, frequency: string = 'daily') => {
      setLoading(true);
      setError(null);

      try {
        const data = await getReturns(assets, startDate, endDate, frequency);
        setReturns(data);
        return data;
      } catch (err: any) {
        const errorMessage = err.response?.data?.detail || err.message || 'Failed to load returns';
        setError(errorMessage);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [setReturns, setLoading, setError]
  );

  const loadCovariance = useCallback(
    async (assets: string[], method: string = 'sample', lookback: number = 252) => {
      setLoading(true);
      setError(null);

      try {
        const data = await getCovariance(assets, method, lookback);
        setCovariance(data);
        return data;
      } catch (err: any) {
        const errorMessage =
          err.response?.data?.detail || err.message || 'Failed to load covariance';
        setError(errorMessage);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [setCovariance, setLoading, setError]
  );

  const loadFactorModel = useCallback(
    async (assets: string[], nFactors: number = 5, lookback: number = 252) => {
      setLoading(true);
      setError(null);

      try {
        const data = await getFactorModel(assets, nFactors, lookback);
        setFactorModel(data);
        return data;
      } catch (err: any) {
        const errorMessage =
          err.response?.data?.detail || err.message || 'Failed to load factor model';
        setError(errorMessage);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [setFactorModel, setLoading, setError]
  );

  const loadExpectedReturns = useCallback(
    async (assets: string[], method: string = 'historical', lookback: number = 252) => {
      setLoading(true);
      setError(null);

      try {
        const data = await getExpectedReturns(assets, method, lookback);
        setExpectedReturns(data.expected_returns);
        return data.expected_returns;
      } catch (err: any) {
        const errorMessage =
          err.response?.data?.detail || err.message || 'Failed to load expected returns';
        setError(errorMessage);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [setExpectedReturns, setLoading, setError]
  );

  // Note: Auto-loading is disabled here to allow manual control in components
  // Components can call load functions explicitly when needed

  return {
    assets,
    returns,
    covariance,
    factorModel,
    expectedReturns,
    isLoadingAssets,
    loadAssets,
    loadReturns,
    loadCovariance,
    loadFactorModel,
    loadExpectedReturns,
  };
}


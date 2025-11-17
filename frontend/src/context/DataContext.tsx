/**
 * Market data context for state management.
 */
'use client';

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import type { Asset, ReturnsData, CovarianceData, FactorModelData } from '../services/dataService';

interface DataContextType {
  // State
  assets: Asset[];
  selectedAssets: string[];
  returns: ReturnsData | null;
  covariance: CovarianceData | null;
  factorModel: FactorModelData | null;
  expectedReturns: number[] | null;
  isLoading: boolean;
  error: string | null;

  // Actions
  setAssets: (assets: Asset[]) => void;
  setSelectedAssets: (assets: string[]) => void;
  setReturns: (returns: ReturnsData | null) => void;
  setCovariance: (covariance: CovarianceData | null) => void;
  setFactorModel: (factorModel: FactorModelData | null) => void;
  setExpectedReturns: (returns: number[] | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearState: () => void;
}

const DataContext = createContext<DataContextType | undefined>(undefined);

export function DataProvider({ children }: { children: ReactNode }) {
  const [assets, setAssets] = useState<Asset[]>([]);
  const [selectedAssets, setSelectedAssets] = useState<string[]>([]);
  const [returns, setReturns] = useState<ReturnsData | null>(null);
  const [covariance, setCovariance] = useState<CovarianceData | null>(null);
  const [factorModel, setFactorModel] = useState<FactorModelData | null>(null);
  const [expectedReturns, setExpectedReturns] = useState<number[] | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const clearState = useCallback(() => {
    setAssets([]);
    setSelectedAssets([]);
    setReturns(null);
    setCovariance(null);
    setFactorModel(null);
    setExpectedReturns(null);
    setIsLoading(false);
    setError(null);
  }, []);

  return (
    <DataContext.Provider
      value={{
        assets,
        selectedAssets,
        returns,
        covariance,
        factorModel,
        expectedReturns,
        isLoading,
        error,
        setAssets,
        setSelectedAssets,
        setReturns,
        setCovariance,
        setFactorModel,
        setExpectedReturns,
        setLoading: setIsLoading,
        setError,
        clearState,
      }}
    >
      {children}
    </DataContext.Provider>
  );
}

export function useData() {
  const context = useContext(DataContext);
  if (context === undefined) {
    throw new Error('useData must be used within a DataProvider');
  }
  return context;
}




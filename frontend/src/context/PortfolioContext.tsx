/**
 * Portfolio context for state management.
 */
'use client';

import React, { createContext, useContext, useState, useCallback, ReactNode } from 'react';
import type { PortfolioOptimizationRequest, PortfolioOptimizationResponse } from '../types/api';

interface PortfolioContextType {
  // State
  request: PortfolioOptimizationRequest | null;
  response: PortfolioOptimizationResponse | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  setRequest: (request: PortfolioOptimizationRequest) => void;
  setResponse: (response: PortfolioOptimizationResponse) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearState: () => void;
}

const PortfolioContext = createContext<PortfolioContextType | undefined>(undefined);

export function PortfolioProvider({ children }: { children: ReactNode }) {
  const [request, setRequest] = useState<PortfolioOptimizationRequest | null>(null);
  const [response, setResponse] = useState<PortfolioOptimizationResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const clearState = useCallback(() => {
    setRequest(null);
    setResponse(null);
    setIsLoading(false);
    setError(null);
  }, []);

  return (
    <PortfolioContext.Provider
      value={{
        request,
        response,
        isLoading,
        error,
        setRequest,
        setResponse,
        setLoading: setIsLoading,
        setError,
        clearState,
      }}
    >
      {children}
    </PortfolioContext.Provider>
  );
}

export function usePortfolio() {
  const context = useContext(PortfolioContext);
  if (context === undefined) {
    throw new Error('usePortfolio must be used within a PortfolioProvider');
  }
  return context;
}




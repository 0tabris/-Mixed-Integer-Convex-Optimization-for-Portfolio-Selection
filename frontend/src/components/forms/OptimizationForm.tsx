/**
 * Main optimization form component.
 */
'use client';

import React, { useState, useEffect } from 'react';
import { usePortfolio } from '../../context/PortfolioContext';
import { usePortfolioOptimization } from '../../hooks/usePortfolioOptimization';
import { useMarketData } from '../../hooks/useMarketData';
import AssetSelector from './AssetSelector';
import ConstraintForm from './ConstraintForm';
import RiskModelForm from './RiskModelForm';
import Button from '../ui/Button';
import Card from '../layout/Card';
import type { PortfolioOptimizationRequest, RiskModel, ConstraintsConfig } from '../../types/api';
import { validatePortfolioRequest, formatValidationErrors } from '../../utils/validation';
import ErrorDisplay from '../status/ErrorDisplay';

export default function OptimizationForm() {
  const { setError, error } = usePortfolio();
  const { optimize } = usePortfolioOptimization();
  const dataContext = useMarketData();
  const { 
    selectedAssets, 
    expectedReturns, 
    covariance, 
    factorModel,
    loadExpectedReturns,
    loadCovariance,
    loadFactorModel,
  } = dataContext;
  const [riskModel, setRiskModel] = useState<RiskModel>({
    type: 'covariance',
    covariance: [],
  });
  const [constraints, setConstraints] = useState<ConstraintsConfig>({
    cardinality: 10,
    regulatory: {
      long_only: true,
    },
  });
  const [validationErrors, setValidationErrors] = useState<Record<string, string>>({});

  // Update risk model when data changes
  useEffect(() => {
    if (riskModel.type === 'covariance' && covariance) {
      setRiskModel({
        type: 'covariance',
        covariance: covariance.covariance,
      });
    } else if (riskModel.type === 'factor' && factorModel) {
      setRiskModel({
        type: 'factor',
        factor: factorModel.factor,
        diagonal: factorModel.diagonal,
      });
    }
  }, [covariance, factorModel, riskModel.type]);

  // Load data when assets change (handled by useMarketData hook automatically)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setValidationErrors({});
    setError(null);

    if (selectedAssets.length === 0) {
      setError('Please select at least one asset');
      return;
    }

    if (!expectedReturns || expectedReturns.length === 0) {
      setError('Expected returns not loaded. Please wait...');
      return;
    }

    const request: PortfolioOptimizationRequest = {
      expected_returns: expectedReturns,
      risk_model: riskModel,
      constraints: constraints,
      use_heuristics: true,
    };

    // Validate request
    const validation = validatePortfolioRequest(request);
    if (!validation.valid) {
      if (validation.errors) {
        const errors = formatValidationErrors(validation.errors);
        setValidationErrors(errors);
        setError('Please fix validation errors');
      } else {
        setError('Invalid request');
      }
      return;
    }

    try {
      await optimize(request);
    } catch (err) {
      // Error is handled by the hook
      console.error('Optimization error:', err);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <Card title="Select Assets">
        <AssetSelector
          selectedAssets={selectedAssets}
          onSelectionChange={(assets) => {
            dataContext.setSelectedAssets(assets);
            // Auto-load data when assets change
            if (assets.length > 0) {
              loadExpectedReturns(assets);
              if (riskModel.type === 'covariance') {
                loadCovariance(assets);
              } else {
                loadFactorModel(assets);
              }
            }
          }}
          maxSelection={constraints.cardinality}
        />
        {validationErrors['expected_returns'] && (
          <p className="mt-2 text-sm text-red-600">{validationErrors['expected_returns']}</p>
        )}
      </Card>

      <RiskModelForm riskModel={riskModel} onChange={setRiskModel} />

      <ConstraintForm
        constraints={constraints}
        onChange={setConstraints}
        nAssets={selectedAssets.length}
      />

      {error && <ErrorDisplay message={error} />}

      <div className="flex justify-end">
        <Button type="submit" isLoading={isLoading} disabled={selectedAssets.length === 0}>
          Optimize Portfolio
        </Button>
      </div>
    </form>
  );
}


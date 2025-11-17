/**
 * Portfolio weights display component.
 */
'use client';

import React from 'react';
import Card from '../layout/Card';

interface PortfolioWeightsProps {
  weights: number[];
  assets?: string[];
  showChart?: boolean;
}

export default function PortfolioWeights({
  weights,
  assets,
  showChart = true,
}: PortfolioWeightsProps) {
  if (!weights || weights.length === 0) {
    return (
      <Card title="Portfolio Weights">
        <p className="text-gray-500">No weights available</p>
      </Card>
    );
  }

  // Get top holdings
  const indexed = weights.map((w, i) => ({
    index: i,
    weight: w,
    asset: assets?.[i] || `Asset ${i + 1}`,
  }));

  const sorted = [...indexed].sort((a, b) => b.weight - a.weight);
  const topHoldings = sorted.filter((item) => item.weight > 0.001).slice(0, 10);

  return (
    <Card title="Portfolio Weights">
      <div className="space-y-4">
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-600">Total Weight:</span>
            <span className="ml-2 font-semibold">
              {(weights.reduce((a, b) => a + b, 0) * 100).toFixed(2)}%
            </span>
          </div>
          <div>
            <span className="text-gray-600">Number of Assets:</span>
            <span className="ml-2 font-semibold">
              {weights.filter((w) => w > 0.001).length}
            </span>
          </div>
        </div>

        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-2">Top Holdings</h4>
          <div className="space-y-2">
            {topHoldings.map((item) => (
              <div key={item.index} className="flex items-center justify-between">
                <span className="text-sm text-gray-700">{item.asset}</span>
                <div className="flex items-center space-x-2">
                  <div className="w-32 bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-primary-600 h-2 rounded-full"
                      style={{ width: `${item.weight * 100}%` }}
                    />
                  </div>
                  <span className="text-sm font-medium w-16 text-right">
                    {(item.weight * 100).toFixed(2)}%
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Card>
  );
}




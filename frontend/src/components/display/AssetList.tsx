/**
 * Asset list component.
 */
'use client';

import React from 'react';
import Card from '../layout/Card';

interface AssetListProps {
  selection: number[];
  assets?: string[];
  weights?: number[];
}

export default function AssetList({ selection, assets, weights }: AssetListProps) {
  const selectedIndices = selection
    .map((s, i) => (s === 1 ? i : -1))
    .filter((i) => i >= 0);

  if (selectedIndices.length === 0) {
    return (
      <Card title="Selected Assets">
        <p className="text-gray-500">No assets selected</p>
      </Card>
    );
  }

  return (
    <Card title={`Selected Assets (${selectedIndices.length})`}>
      <div className="space-y-2">
        {selectedIndices.map((index) => (
          <div
            key={index}
            className="flex items-center justify-between p-2 bg-gray-50 rounded"
          >
            <span className="text-sm font-medium text-gray-900">
              {assets?.[index] || `Asset ${index + 1}`}
            </span>
            {weights && weights[index] > 0 && (
              <span className="text-sm text-gray-600">
                {(weights[index] * 100).toFixed(2)}%
              </span>
            )}
          </div>
        ))}
      </div>
    </Card>
  );
}




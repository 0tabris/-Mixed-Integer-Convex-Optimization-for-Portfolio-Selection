/**
 * Risk model form component.
 */
'use client';

import React, { useState } from 'react';
import Card from '../layout/Card';
import Input from '../ui/Input';
import type { RiskModel } from '../../types/api';

interface RiskModelFormProps {
  riskModel: RiskModel;
  onChange: (riskModel: RiskModel) => void;
}

export default function RiskModelForm({ riskModel, onChange }: RiskModelFormProps) {
  const [modelType, setModelType] = useState<'covariance' | 'factor'>(riskModel.type);

  const handleTypeChange = (type: 'covariance' | 'factor') => {
    setModelType(type);
    if (type === 'covariance') {
      onChange({
        type: 'covariance',
        covariance: riskModel.covariance || [],
      });
    } else {
      onChange({
        type: 'factor',
        factor: riskModel.factor || [],
        diagonal: riskModel.diagonal || [],
      });
    }
  };

  return (
    <Card title="Risk Model">
      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Model Type
          </label>
          <div className="flex space-x-4">
            <label className="flex items-center">
              <input
                type="radio"
                value="covariance"
                checked={modelType === 'covariance'}
                onChange={() => handleTypeChange('covariance')}
                className="mr-2"
              />
              <span>Full Covariance Matrix</span>
            </label>
            <label className="flex items-center">
              <input
                type="radio"
                value="factor"
                checked={modelType === 'factor'}
                onChange={() => handleTypeChange('factor')}
                className="mr-2"
              />
              <span>Factor Model</span>
            </label>
          </div>
        </div>

        {modelType === 'covariance' ? (
          <div className="p-4 bg-gray-50 rounded">
            <p className="text-sm text-gray-600">
              Covariance matrix will be estimated from historical data or provided via API.
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            <Input
              label="Number of Factors"
              type="number"
              min="1"
              max="50"
              value={
                riskModel.factor ? riskModel.factor.length > 0 ? riskModel.factor[0].length : '' : ''
              }
              onChange={(e) => {
                // This is a placeholder - in production, would update factor model
              }}
            />
            <div className="p-4 bg-gray-50 rounded">
              <p className="text-sm text-gray-600">
                Factor model will be estimated from historical data or provided via API.
              </p>
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}




/**
 * Asset selector component.
 */
'use client';

import React, { useState, useEffect } from 'react';
import { getAssets, type Asset } from '../../services/dataService';
import Input from '../ui/Input';
import Button from '../ui/Button';

interface AssetSelectorProps {
  selectedAssets: string[];
  onSelectionChange: (assets: string[]) => void;
  maxSelection?: number;
}

export default function AssetSelector({
  selectedAssets,
  onSelectionChange,
  maxSelection,
}: AssetSelectorProps) {
  const [assets, setAssets] = useState<Asset[]>([]);
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    loadAssets();
  }, []);

  const loadAssets = async () => {
    setLoading(true);
    try {
      const data = await getAssets(undefined, 100);
      setAssets(data.assets);
    } catch (error) {
      console.error('Error loading assets:', error);
    } finally {
      setLoading(false);
    }
  };

  const filteredAssets = assets.filter(
    (asset) =>
      asset.ticker.toLowerCase().includes(searchTerm.toLowerCase()) ||
      asset.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const toggleAsset = (ticker: string) => {
    if (selectedAssets.includes(ticker)) {
      onSelectionChange(selectedAssets.filter((a) => a !== ticker));
    } else {
      if (!maxSelection || selectedAssets.length < maxSelection) {
        onSelectionChange([...selectedAssets, ticker]);
      }
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <Input
          label="Search Assets"
          type="text"
          placeholder="Search by ticker or name..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {loading ? (
        <div className="text-center py-4 text-gray-500">Loading assets...</div>
      ) : (
        <div className="border rounded-lg max-h-96 overflow-y-auto">
          <div className="p-2 space-y-1">
            {filteredAssets.map((asset) => (
              <label
                key={asset.id}
                className={`flex items-center p-2 rounded cursor-pointer hover:bg-gray-50 ${
                  selectedAssets.includes(asset.ticker) ? 'bg-primary-50' : ''
                }`}
              >
                <input
                  type="checkbox"
                  checked={selectedAssets.includes(asset.ticker)}
                  onChange={() => toggleAsset(asset.ticker)}
                  className="mr-3 h-4 w-4 text-primary-600 focus:ring-primary-500"
                  disabled={
                    !selectedAssets.includes(asset.ticker) &&
                    maxSelection !== undefined &&
                    selectedAssets.length >= maxSelection
                  }
                />
                <div className="flex-1">
                  <div className="font-medium text-gray-900">{asset.ticker}</div>
                  <div className="text-sm text-gray-500">{asset.name}</div>
                </div>
                <span className="text-xs text-gray-400">{asset.sector}</span>
              </label>
            ))}
          </div>
        </div>
      )}

      {maxSelection && (
        <div className="text-sm text-gray-600">
          Selected: {selectedAssets.length} / {maxSelection}
        </div>
      )}
    </div>
  );
}




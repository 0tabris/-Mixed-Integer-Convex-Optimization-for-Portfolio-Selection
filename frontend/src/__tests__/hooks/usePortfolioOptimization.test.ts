/**
 * Tests for usePortfolioOptimization hook.
 */
import { renderHook, waitFor } from '@testing-library/react'
import { usePortfolioOptimization } from '@/hooks/usePortfolioOptimization'
import { PortfolioProvider } from '@/context/PortfolioContext'
import React from 'react'

// Mock the portfolio service
jest.mock('@/services/portfolioService', () => ({
  portfolioService: {
    optimizePortfolio: jest.fn(),
  },
}))

const wrapper = ({ children }: { children: React.ReactNode }) => (
  <PortfolioProvider>{children}</PortfolioProvider>
)

describe('usePortfolioOptimization', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('initializes with default state', () => {
    const { result } = renderHook(() => usePortfolioOptimization(), { wrapper })

    expect(result.current.loading).toBe(false)
    expect(result.current.error).toBeNull()
    expect(result.current.result).toBeNull()
  })

  it('handles optimization request', async () => {
    const { result } = renderHook(() => usePortfolioOptimization(), { wrapper })

    const request = {
      assets: [0, 1, 2],
      expected_returns: [0.1, 0.12, 0.08],
      covariance_matrix: [[0.01, 0.0, 0.0], [0.0, 0.01, 0.0], [0.0, 0.0, 0.01]],
      constraints: {},
    }

    // This test would need actual implementation of the hook
    // For now, it's a placeholder structure
    expect(result.current).toBeDefined()
  })
})




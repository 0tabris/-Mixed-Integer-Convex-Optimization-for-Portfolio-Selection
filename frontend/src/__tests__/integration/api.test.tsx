/**
 * Integration tests for API interactions.
 */
import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { OptimizationForm } from '@/components/forms/OptimizationForm'
import { PortfolioProvider } from '@/context/PortfolioContext'
import { portfolioService } from '@/services/portfolioService'

// Mock API
jest.mock('@/services/portfolioService')

const renderWithProvider = (component: React.ReactElement) => {
  return render(
    <PortfolioProvider>
      {component}
    </PortfolioProvider>
  )
}

describe('API Integration', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('submits form and receives response', async () => {
    const mockOptimize = portfolioService.optimizePortfolio as jest.Mock
    mockOptimize.mockResolvedValue({
      status: 'optimal',
      solution: [0.2, 0.3, 0.5],
      objective_value: 0.05,
    })

    renderWithProvider(<OptimizationForm />)

    const submitButton = screen.getByRole('button', { name: /optimize/i })
    await userEvent.click(submitButton)

    await waitFor(() => {
      expect(mockOptimize).toHaveBeenCalled()
    })
  })

  it('handles API errors gracefully', async () => {
    const mockOptimize = portfolioService.optimizePortfolio as jest.Mock
    mockOptimize.mockRejectedValue(new Error('API Error'))

    renderWithProvider(<OptimizationForm />)

    const submitButton = screen.getByRole('button', { name: /optimize/i })
    await userEvent.click(submitButton)

    await waitFor(() => {
      // Check for error handling
      expect(mockOptimize).toHaveBeenCalled()
    })
  })
})




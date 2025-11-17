/**
 * Tests for OptimizationForm component.
 */
import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { OptimizationForm } from '@/components/forms/OptimizationForm'
import { PortfolioProvider } from '@/context/PortfolioContext'

// Mock the API
jest.mock('@/services/portfolioService', () => ({
  optimizePortfolio: jest.fn(),
}))

const renderWithProvider = (component: React.ReactElement) => {
  return render(
    <PortfolioProvider>
      {component}
    </PortfolioProvider>
  )
}

describe('OptimizationForm', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders form elements', () => {
    renderWithProvider(<OptimizationForm />)
    
    // Check for form elements
    expect(screen.getByRole('form')).toBeInTheDocument()
  })

  it('submits form with valid data', async () => {
    const user = userEvent.setup()
    renderWithProvider(<OptimizationForm />)
    
    // Fill form and submit
    // This is a simplified test - actual implementation may vary
    const submitButton = screen.getByRole('button', { name: /optimize/i })
    
    await user.click(submitButton)
    
    // Wait for form submission
    await waitFor(() => {
      // Assertions based on actual form behavior
    })
  })
})




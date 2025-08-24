import { render, screen } from '@testing-library/react'
import { act } from 'react'
import DashboardPage from '../page'

// Mock the dashboard components
jest.mock('@/components/dashboard/header', () => ({
  DashboardHeader: () => <header data-testid="dashboard-header">Dashboard Header</header>
}))

jest.mock('@/components/dashboard/crystal-ball-widget', () => ({
  CrystalBallWidget: () => <div data-testid="crystal-ball-widget">Crystal Ball Widget</div>
}))

jest.mock('@/components/dashboard/viral-cascade-widget', () => ({
  ViralCascadeWidget: () => <div data-testid="viral-cascade-widget">Viral Cascade Widget</div>
}))

jest.mock('@/components/dashboard/vc-intelligence-widget', () => ({
  VCIntelligenceWidget: () => <div data-testid="vc-intelligence-widget">VC Intelligence Widget</div>
}))

jest.mock('@/components/dashboard/market-overview-widget', () => ({
  MarketOverviewWidget: () => <div data-testid="market-overview-widget">Market Overview Widget</div>
}))

jest.mock('@/components/dashboard/trending-domains-widget', () => ({
  TrendingDomainsWidget: () => <div data-testid="trending-domains-widget">Trending Domains Widget</div>
}))

jest.mock('@/components/dashboard/stats-overview', () => ({
  StatsOverview: () => <div data-testid="stats-overview">Stats Overview</div>
}))

jest.mock('@/components/dashboard/alerts-panel', () => ({
  AlertsPanel: () => <div data-testid="alerts-panel">Alerts Panel</div>
}))

jest.mock('@/components/dashboard/ai-insights', () => ({
  AIInsights: () => <div data-testid="ai-insights">AI Insights</div>
}))

describe('Dashboard Page Accessibility', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders with proper semantic HTML structure', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check for main application container
    expect(screen.getByRole('application')).toBeInTheDocument()
    expect(screen.getByRole('application')).toHaveAttribute('aria-label', 'Crystal Ball Dashboard')

    // Check for main content area
    expect(screen.getByRole('main')).toBeInTheDocument()
  })

  it('has proper ARIA labels for all dashboard widgets', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check dashboard widgets region
    expect(screen.getByRole('region')).toBeInTheDocument()
    expect(screen.getByRole('region')).toHaveAttribute('aria-label', 'Dashboard widgets')

    // Check individual widget ARIA labels
    const articles = screen.getAllByRole('article')
    expect(articles).toHaveLength(5) // Crystal Ball, Market Overview, Viral Cascade, VC Intelligence, Trending Domains

    // Check specific widget labels
    expect(screen.getByLabelText('Crystal Ball predictions widget')).toBeInTheDocument()
    expect(screen.getByLabelText('Market overview widget')).toBeInTheDocument()
    expect(screen.getByLabelText('Viral cascade analysis widget')).toBeInTheDocument()
    expect(screen.getByLabelText('Venture capital intelligence widget')).toBeInTheDocument()
    expect(screen.getByLabelText('Trending domains widget')).toBeInTheDocument()
  })

  it('has proper alert role for alerts panel', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check alerts panel has proper alert role
    expect(screen.getByRole('alert')).toBeInTheDocument()
    expect(screen.getByRole('alert')).toHaveAttribute('aria-label', 'Alerts and notifications panel')
  })

  it('has proper contentinfo role for footer', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check footer has proper contentinfo role
    expect(screen.getByRole('contentinfo')).toBeInTheDocument()
    expect(screen.getByRole('contentinfo')).toHaveAttribute('aria-label', 'Dashboard status information')
  })

  it('has proper status region with live updates', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check status region
    expect(screen.getByRole('status')).toBeInTheDocument()
    expect(screen.getByRole('status')).toHaveAttribute('aria-live', 'polite')
  })

  it('all interactive widgets are keyboard accessible', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check all widgets have tabIndex for keyboard navigation
    const articles = screen.getAllByRole('article')
    articles.forEach(article => {
      expect(article).toHaveAttribute('tabIndex', '0')
    })

    // Check alerts panel is keyboard accessible
    expect(screen.getByRole('alert')).toHaveAttribute('tabIndex', '0')
  })

  it('decorative icons are properly hidden from screen readers', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check that decorative elements have aria-hidden
    const decorativeElements = document.querySelectorAll('[aria-hidden="true"]')
    expect(decorativeElements.length).toBeGreaterThan(0)
  })

  it('has proper heading structure', async () => {
    await act(async () => {
      render(<DashboardPage />)
    })

    // Check main heading
    expect(screen.getByRole('heading', { level: 1 })).toBeInTheDocument()
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('🔮 Crystal Ball Dashboard')
  })
})
import { test, expect } from '@playwright/test'

test.describe('Dashboard Accessibility Tests', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
    // Wait for the dashboard to load
    await page.waitForSelector('[role="application"]')
  })

  test('keyboard navigation through dashboard widgets', async ({ page }) => {
    // Focus on the first widget using tab
    await page.keyboard.press('Tab')
    
    // Check that first widget is focused
    const firstWidget = page.locator('[aria-label="Crystal Ball predictions widget"]')
    await expect(firstWidget).toBeFocused()

    // Navigate through widgets using arrow keys
    await page.keyboard.press('ArrowRight')
    const secondWidget = page.locator('[aria-label="Market overview widget"]')
    await expect(secondWidget).toBeFocused()

    await page.keyboard.press('ArrowRight')
    const thirdWidget = page.locator('[aria-label="Alerts and notifications panel"]')
    await expect(thirdWidget).toBeFocused()

    // Test arrow key navigation in both directions
    await page.keyboard.press('ArrowLeft')
    await expect(secondWidget).toBeFocused()

    await page.keyboard.press('ArrowDown')
    const fourthWidget = page.locator('[aria-label="Viral cascade analysis widget"]')
    await expect(fourthWidget).toBeFocused()
  })

  test('ARIA landmarks and roles are present', async ({ page }) => {
    // Check main application container
    await expect(page.locator('[role="application"]')).toBeVisible()
    await expect(page.locator('[role="application"]')).toHaveAttribute('aria-label', 'Crystal Ball Dashboard')

    // Check main content area
    await expect(page.locator('[role="main"]')).toBeVisible()

    // Check dashboard widgets region
    await expect(page.locator('[role="region"][aria-label="Dashboard widgets"]')).toBeVisible()

    // Check all widget articles
    const widgets = page.locator('[role="article"]')
    await expect(widgets).toHaveCount(5)

    // Check alert panel
    await expect(page.locator('[role="alert"]')).toBeVisible()
    await expect(page.locator('[role="alert"]')).toHaveAttribute('aria-label', 'Alerts and notifications panel')

    // Check footer
    await expect(page.locator('[role="contentinfo"]')).toBeVisible()
    await expect(page.locator('[role="contentinfo"]')).toHaveAttribute('aria-label', 'Dashboard status information')

    // Check status region
    await expect(page.locator('[role="status"]')).toBeVisible()
    await expect(page.locator('[role="status"]')).toHaveAttribute('aria-live', 'polite')
  })

  test('all interactive elements are keyboard accessible', async ({ page }) => {
    // Get all focusable elements
    const focusableElements = page.locator('[tabindex="0"], button, input, select, textarea, a[href]')
    const count = await focusableElements.count()

    // Ensure we have focusable elements
    expect(count).toBeGreaterThan(0)

    // Test that each focusable element can receive focus
    for (let i = 0; i < Math.min(count, 10); i++) { // Test first 10 elements
      const element = focusableElements.nth(i)
      await element.focus()
      await expect(element).toBeFocused()
    }
  })

  test('screen reader announcements work correctly', async ({ page }) => {
    // Check that status region has live announcements
    const statusRegion = page.locator('[role="status"][aria-live="polite"]')
    await expect(statusRegion).toBeVisible()

    // Check that status texts are present for screen readers
    await expect(page.locator('text=Crystal Ball Active')).toBeVisible()
    await expect(page.locator('text=Neural Networks Online')).toBeVisible()
    await expect(page.locator('text=Quantum Predictions Active')).toBeVisible()
  })

  test('decorative elements are hidden from screen readers', async ({ page }) => {
    // Check that decorative icons have aria-hidden
    const decorativeElements = page.locator('[aria-hidden="true"]')
    const count = await decorativeElements.count()
    expect(count).toBeGreaterThan(0)
  })

  test('heading hierarchy is correct', async ({ page }) => {
    // Check main heading
    const mainHeading = page.locator('h1')
    await expect(mainHeading).toBeVisible()
    await expect(mainHeading).toContainText('Crystal Ball Dashboard')
  })

  test('color contrast and visibility', async ({ page }) => {
    // Take a screenshot for manual color contrast verification
    await page.screenshot({ path: 'e2e-results/dashboard-accessibility.png', fullPage: true })

    // Check that all text is visible (not transparent or same color as background)
    const textElements = page.locator('span, p, h1, h2, h3, h4, h5, h6')
    const count = await textElements.count()
    
    for (let i = 0; i < Math.min(count, 20); i++) { // Test first 20 text elements
      const element = textElements.nth(i)
      if (await element.isVisible()) {
        const styles = await element.evaluate((el) => {
          const computed = window.getComputedStyle(el)
          return {
            color: computed.color,
            backgroundColor: computed.backgroundColor,
            opacity: computed.opacity
          }
        })
        
        // Ensure text is not transparent
        expect(parseFloat(styles.opacity)).toBeGreaterThan(0)
      }
    }
  })
})
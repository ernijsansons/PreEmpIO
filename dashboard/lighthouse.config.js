module.exports = {
  extends: 'lighthouse:default',
  settings: {
    onlyCategories: ['accessibility'],
    chromeFlags: ['--headless', '--no-sandbox', '--disable-dev-shm-usage'],
    output: ['json', 'html'],
    outputPath: './lighthouse-results/accessibility',
  },
};
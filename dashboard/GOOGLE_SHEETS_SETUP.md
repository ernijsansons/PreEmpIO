# Google Sheets Setup for Domain Radar Dashboard

## 📊 Step 1: Set Up Your Google Sheet

Your sheet should have these columns in Row 1:
- **A1:** Domain
- **B1:** Score
- **C1:** Price
- **D1:** Status
- **E1:** Prediction
- **F1:** Confidence
- **G1:** Category

## 📝 Step 2: Add Sample Data

Here's example data to copy into your sheet:

| Domain | Score | Price | Status | Prediction | Confidence | Category |
|--------|-------|-------|---------|------------|------------|-----------|
| quantumai.com | 98 | 250000 | HOT | Exponential growth in AI quantum computing convergence | 94 | AI/ML |
| neurallabs.ai | 96 | 180000 | HOT | Neural network focus driving enterprise adoption | 87 | AI/ML |
| defiprotocol.io | 93 | 150000 | RISING | DeFi evolution with institutional adoption | 82 | Crypto |
| healthtech.co | 89 | 75000 | EMERGING | Digital health transformation accelerating | 78 | Health |
| metaverse.tech | 86 | 95000 | RISING | VR/AR convergence creating new opportunities | 75 | Tech |
| aiinfra.dev | 94 | 125000 | HOT | Enterprise AI infrastructure gap opportunity | 89 | AI/ML |
| quantumnet.io | 91 | 110000 | RISING | Quantum networking breakthrough imminent | 85 | Quantum |
| biotech.ai | 88 | 85000 | EMERGING | AI-driven drug discovery revolution | 76 | Health |
| web3labs.co | 85 | 65000 | EMERGING | Web3 developer tools ecosystem growing | 72 | Crypto |
| edgecompute.io | 92 | 140000 | HOT | Edge AI computing demand surge | 88 | Tech |

## 🚀 Step 3: Publish Your Sheet

1. In your Google Sheet, go to **File → Share → Publish to web**
2. In the dialog that appears:
   - Select **Entire Document**
   - Choose **Comma-separated values (.csv)** from the dropdown
   - Click **Publish**
3. Copy the generated URL (it will look like: `https://docs.google.com/spreadsheets/d/e/.../pub?output=csv`)

## 💻 Step 4: Connect to Dashboard

1. Open the dashboard: `dashboard-sheets.html`
2. Paste your published CSV URL when prompted
3. The dashboard will automatically update every 60 seconds!

## ✨ Features

- **Live Updates:** Dashboard refreshes every minute
- **No API Keys:** Uses public CSV export
- **Easy Editing:** Just update the Google Sheet
- **Free Forever:** No costs involved

## 🎯 Pro Tips

1. **Formulas:** Use Google Sheets formulas to calculate scores
2. **Conditional Formatting:** Color-code your sheet for visual management
3. **Multiple Users:** Share the sheet for team collaboration
4. **Automation:** Use Google Apps Script to auto-update data
5. **History:** Keep old data in separate sheets for tracking

## 📈 Status Values
- **HOT:** Immediate action required (red badge)
- **RISING:** Growing opportunity (orange badge)
- **EMERGING:** Early stage potential (yellow badge)
- **NEW:** Recently added (gray badge)

Your dashboard will automatically calculate:
- Total domains tracked
- Average AI score
- Total portfolio value
- Number of hot domains
- Category breakdowns
- Recent changes
"use client"

import React, { useState, useEffect, useCallback } from 'react'
import { motion } from 'framer-motion'
import { 
  Brain, 
  Database, 
  RefreshCw, 
  AlertCircle, 
  CheckCircle, 
  XCircle,
  ExternalLink,
  Settings,
  Download,
  Upload
} from 'lucide-react'

interface DomainData {
  Domain: string
  Score: number
  Price: number
  Status: string
  Prediction: string
  Confidence: number
  Category: string
}

interface ConnectionStatus {
  connected: boolean
  lastUpdate: string
  error?: string
}

export function DataDashboard() {
  const [data, setData] = useState<DomainData[]>([])
  const [loading, setLoading] = useState(false)
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>({
    connected: false,
    lastUpdate: 'Never'
  })
  const [sheetUrl, setSheetUrl] = useState('')
  const [showSetup, setShowSetup] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [autoRefresh, setAutoRefresh] = useState(false)
  const [refreshInterval, setRefreshInterval] = useState<NodeJS.Timeout | null>(null)

  // Load saved sheet URL from localStorage
  useEffect(() => {
    const savedUrl = localStorage.getItem('sheetUrl')
    if (savedUrl) {
      setSheetUrl(savedUrl)
      loadData(savedUrl)
    }
  }, [])

  // Auto-refresh logic
  useEffect(() => {
    if (autoRefresh && sheetUrl) {
      const interval = setInterval(() => {
        loadData(sheetUrl)
      }, 30000) // Refresh every 30 seconds
      setRefreshInterval(interval)
      
      return () => {
        if (interval) clearInterval(interval)
      }
    } else if (refreshInterval) {
      clearInterval(refreshInterval)
      setRefreshInterval(null)
    }
  }, [autoRefresh, sheetUrl])

  const loadData = useCallback(async (url: string) => {
    setLoading(true)
    setError(null)
    
    try {
      // Try direct fetch first
      let response = await fetch(url)
      
      // If CORS error, try with proxy
      if (!response.ok) {
        const proxyUrl = `https://api.allorigins.win/raw?url=${encodeURIComponent(url)}`
        response = await fetch(proxyUrl)
      }
      
      if (!response.ok) {
        throw new Error(`Failed to fetch data: ${response.status}`)
      }
      
      const csvText = await response.text()
      const parsedData = parseCSV(csvText)
      
      setData(parsedData)
      setConnectionStatus({
        connected: true,
        lastUpdate: new Date().toLocaleTimeString()
      })
      
      // Save URL to localStorage
      localStorage.setItem('sheetUrl', url)
      
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Unknown error occurred'
      setError(errorMessage)
      setConnectionStatus({
        connected: false,
        lastUpdate: 'Failed',
        error: errorMessage
      })
    } finally {
      setLoading(false)
    }
  }, [])

  const parseCSV = (csvText: string): DomainData[] => {
    const lines = csvText.trim().split('\n')
    const headers = lines[0].split(',').map(h => h.trim().replace(/"/g, ''))
    
    return lines.slice(1).map(line => {
      const values = line.split(',').map(v => v.trim().replace(/"/g, ''))
      const row: any = {}
      
      headers.forEach((header, index) => {
        row[header] = values[index] || ''
      })
      
      return {
        Domain: row.Domain || '',
        Score: parseFloat(row.Score) || 0,
        Price: parseFloat(row.Price) || 0,
        Status: row.Status || '',
        Prediction: row.Prediction || '',
        Confidence: parseFloat(row.Confidence) || 0,
        Category: row.Category || ''
      }
    }).filter(item => item.Domain) // Filter out empty rows
  }

  const handleConnect = () => {
    if (sheetUrl.trim()) {
      loadData(sheetUrl.trim())
    }
  }

  const exportData = () => {
    const csvContent = [
      ['Domain', 'Score', 'Price', 'Status', 'Prediction', 'Confidence', 'Category'],
      ...data.map(item => [
        item.Domain,
        item.Score,
        item.Price,
        item.Status,
        item.Prediction,
        item.Confidence,
        item.Category
      ])
    ].map(row => row.join(',')).join('\n')
    
    const blob = new Blob([csvContent], { type: 'text/csv' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'domain-data.csv'
    a.click()
    window.URL.revokeObjectURL(url)
  }

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'available':
        return 'text-green-500'
      case 'taken':
        return 'text-red-500'
      case 'pending':
        return 'text-yellow-500'
      default:
        return 'text-gray-500'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'available':
        return <CheckCircle className="w-4 h-4 text-green-500" />
      case 'taken':
        return <XCircle className="w-4 h-4 text-red-500" />
      case 'pending':
        return <AlertCircle className="w-4 h-4 text-yellow-500" />
      default:
        return <AlertCircle className="w-4 h-4 text-gray-500" />
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-indigo-900 text-white">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b border-white/20 backdrop-blur-xl bg-white/10">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="crystal-orb w-12 h-12 flex items-center justify-center animate-pulse-glow">
                <Brain className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold gradient-text">Domain Radar</h1>
                <p className="text-sm text-gray-400">Live Data Dashboard</p>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-sm text-gray-400">
                Last update: {connectionStatus.lastUpdate}
              </div>
              <div className="flex items-center space-x-2">
                <div className={`w-2 h-2 rounded-full ${
                  connectionStatus.connected ? 'bg-green-500 animate-pulse' : 'bg-red-500'
                }`} />
                <span className="text-sm">
                  {connectionStatus.connected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {/* Connection Panel */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8 glass-card rounded-lg p-6"
        >
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold">📊 Connect to Your Data</h2>
            <button
              onClick={() => setShowSetup(!showSetup)}
              className="flex items-center space-x-2 px-3 py-1 text-sm bg-white/10 rounded-lg hover:bg-white/20 transition-colors"
            >
              <Settings className="w-4 h-4" />
              <span>Setup</span>
            </button>
          </div>

          {showSetup && (
            <motion.div 
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              className="mb-4 p-4 bg-white/5 rounded-lg"
            >
              <h3 className="font-semibold mb-2">Google Sheets Setup Instructions:</h3>
              <ol className="list-decimal list-inside space-y-1 text-sm text-gray-300">
                <li>Create a Google Sheet with columns: Domain, Score, Price, Status, Prediction, Confidence, Category</li>
                <li>Add your domain data to the sheet</li>
                <li>Go to File → Share → Publish to web</li>
                <li>Select "Comma-separated values (.csv)" format</li>
                <li>Copy the published URL and paste it below</li>
              </ol>
            </motion.div>
          )}

          <div className="flex space-x-2">
            <input
              type="text"
              value={sheetUrl}
              onChange={(e) => setSheetUrl(e.target.value)}
              placeholder="Paste your Google Sheets CSV URL here..."
              className="flex-1 px-4 py-2 rounded-lg bg-white/10 border border-white/20 text-white placeholder-gray-400"
            />
            <button
              onClick={handleConnect}
              disabled={loading || !sheetUrl.trim()}
              className="px-6 py-2 bg-blue-500 hover:bg-blue-600 disabled:bg-gray-600 disabled:cursor-not-allowed rounded-lg font-semibold transition-colors flex items-center space-x-2"
            >
              {loading ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <Database className="w-4 h-4" />
              )}
              <span>Connect</span>
            </button>
          </div>

          <div className="flex items-center space-x-4 mt-4">
            <label className="flex items-center space-x-2 text-sm">
              <input
                type="checkbox"
                checked={autoRefresh}
                onChange={(e) => setAutoRefresh(e.target.checked)}
                className="rounded"
              />
              <span>Auto-refresh every 30s</span>
            </label>
            {data.length > 0 && (
              <button
                onClick={exportData}
                className="flex items-center space-x-2 px-3 py-1 text-sm bg-green-600 hover:bg-green-700 rounded-lg transition-colors"
              >
                <Download className="w-4 h-4" />
                <span>Export CSV</span>
              </button>
            )}
          </div>
        </motion.div>

        {/* Error Display */}
        {error && (
          <motion.div 
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6 p-4 bg-red-500/20 border border-red-500/30 rounded-lg"
          >
            <div className="flex items-center space-x-2">
              <AlertCircle className="w-5 h-5 text-red-400" />
              <span className="text-red-400 font-medium">Error: {error}</span>
            </div>
          </motion.div>
        )}

        {/* Data Table */}
        {data.length > 0 && (
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card rounded-lg overflow-hidden"
          >
            <div className="p-6 border-b border-white/20">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold">Domain Data ({data.length} domains)</h2>
                <button
                  onClick={() => loadData(sheetUrl)}
                  disabled={loading}
                  className="flex items-center space-x-2 px-3 py-1 text-sm bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 rounded-lg transition-colors"
                >
                  <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                  <span>Refresh</span>
                </button>
              </div>
            </div>
            
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-white/5">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Domain</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Score</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Price</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Status</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Prediction</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Confidence</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Category</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/10">
                  {data.map((item, index) => (
                    <tr key={index} className="hover:bg-white/5 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center space-x-2">
                          <span className="font-medium">{item.Domain}</span>
                          <a
                            href={`https://${item.Domain}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-blue-400 hover:text-blue-300"
                          >
                            <ExternalLink className="w-3 h-3" />
                          </a>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm">{item.Score.toFixed(2)}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm">${item.Price.toLocaleString()}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center space-x-2">
                          {getStatusIcon(item.Status)}
                          <span className={`text-sm ${getStatusColor(item.Status)}`}>
                            {item.Status}
                          </span>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm">{item.Prediction}</span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center space-x-2">
                          <div className="w-16 bg-gray-700 rounded-full h-2">
                            <div 
                              className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                              style={{ width: `${item.Confidence}%` }}
                            />
                          </div>
                          <span className="text-sm">{item.Confidence}%</span>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="text-sm bg-white/10 px-2 py-1 rounded-full">
                          {item.Category}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </motion.div>
        )}

        {/* Empty State */}
        {!loading && data.length === 0 && !error && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-12"
          >
            <Database className="w-16 h-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-300 mb-2">No Data Connected</h3>
            <p className="text-gray-400 mb-4">
              Connect to your Google Sheets to start viewing domain data
            </p>
            <button
              onClick={() => setShowSetup(true)}
              className="px-6 py-2 bg-blue-500 hover:bg-blue-600 rounded-lg font-semibold transition-colors"
            >
              Setup Connection
            </button>
          </motion.div>
        )}
      </main>
    </div>
  )
}

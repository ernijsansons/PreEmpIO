"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  TrendingDown,
  Globe, 
  DollarSign,
  Activity,
  Zap,
  Target,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
  Eye,
  Calendar
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'

interface MarketMetric {
  label: string
  value: string
  change: number
  trend: 'up' | 'down' | 'neutral'
  icon: React.ReactNode
  color: string
}

interface DomainCategory {
  category: string
  avgPrice: number
  sales: number
  growth: number
  hotness: number
  examples: string[]
}

interface MarketOverviewData {
  totalMarketValue: number
  dailyTransactions: number
  avgPriceChange: number
  marketSentiment: 'bullish' | 'bearish' | 'neutral'
  metrics: MarketMetric[]
  categories: DomainCategory[]
  trends: {
    rising: string[]
    declining: string[]
    emerging: string[]
  }
}

export function MarketOverviewWidget() {
  const [marketData, setMarketData] = useState<MarketOverviewData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [selectedCategory, setSelectedCategory] = useState(0)

  useEffect(() => {
    const loadMarketData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      const mockData: MarketOverviewData = {
        totalMarketValue: 4200000000,
        dailyTransactions: 1247,
        avgPriceChange: 12.3,
        marketSentiment: 'bullish',
        metrics: [
          {
            label: 'Market Cap',
            value: '$4.2B',
            change: 8.7,
            trend: 'up',
            icon: <DollarSign className="w-4 h-4" />,
            color: 'text-green-500'
          },
          {
            label: 'Daily Volume',
            value: '1,247',
            change: 15.2,
            trend: 'up',
            icon: <Activity className="w-4 h-4" />,
            color: 'text-blue-500'
          },
          {
            label: 'Avg Price',
            value: '$12,450',
            change: 12.3,
            trend: 'up',
            icon: <Target className="w-4 h-4" />,
            color: 'text-purple-500'
          },
          {
            label: 'Listings',
            value: '45,892',
            change: -2.1,
            trend: 'down',
            icon: <Globe className="w-4 h-4" />,
            color: 'text-orange-500'
          }
        ],
        categories: [
          {
            category: 'AI Domains',
            avgPrice: 89000,
            sales: 234,
            growth: 156.7,
            hotness: 98,
            examples: ['quantumai.com', 'neurallabs.ai', 'deepmind.co']
          },
          {
            category: 'Crypto/Blockchain',
            avgPrice: 67000,
            sales: 189,
            growth: 89.4,
            hotness: 87,
            examples: ['defiprotocol.com', 'web3labs.io', 'cryptovault.co']
          },
          {
            category: 'Tech Startups',
            avgPrice: 45000,
            sales: 567,
            growth: 34.2,
            hotness: 79,
            examples: ['techstartup.com', 'innovation.io', 'disrupt.co']
          },
          {
            category: 'E-commerce',
            avgPrice: 23000,
            sales: 892,
            growth: 12.8,
            hotness: 65,
            examples: ['shopfast.com', 'buyonline.co', 'marketplace.io']
          }
        ],
        trends: {
          rising: ['Quantum Computing', 'Neural Networks', 'Metaverse', 'Web3'],
          declining: ['NFT Projects', 'Meme Coins', 'VR Gaming'],
          emerging: ['AGI Safety', 'Edge Computing', 'Neuromorphic AI', 'Quantum AI']
        }
      }
      
      setMarketData(mockData)
      setIsLoading(false)
    }

    loadMarketData()
  }, [])

  if (isLoading) {
    return (
      <Card className="glass-card h-full">
        <CardHeader>
          <CardTitle className="text-lg gradient-text flex items-center">
            <Globe className="w-5 h-5 mr-2" />
            🌍 Market Overview
          </CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center space-y-4">
            <div className="w-12 h-12 mx-auto rounded-full bg-gradient-to-r from-blue-500 to-purple-500 flex items-center justify-center animate-pulse">
              <Activity className="w-5 h-5 text-white" />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium">Loading market data...</p>
              <p className="text-xs text-muted-foreground">Analyzing trends</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!marketData) return null

  const formatCurrency = (amount: number) => {
    if (amount >= 1000000) {
      return `$${(amount / 1000000).toFixed(1)}M`
    } else if (amount >= 1000) {
      return `$${(amount / 1000).toFixed(0)}K`
    } else {
      return `$${amount}`
    }
  }

  const getTrendIcon = (trend: 'up' | 'down' | 'neutral') => {
    switch (trend) {
      case 'up': return <ArrowUpRight className="w-3 h-3 text-green-500" />
      case 'down': return <ArrowDownRight className="w-3 h-3 text-red-500" />
      case 'neutral': return <Minus className="w-3 h-3 text-gray-500" />
    }
  }

  const getSentimentColor = (sentiment: string) => {
    switch (sentiment) {
      case 'bullish': return 'text-green-500'
      case 'bearish': return 'text-red-500'
      case 'neutral': return 'text-gray-500'
      default: return 'text-gray-500'
    }
  }

  return (
    <Card className="glass-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg gradient-text flex items-center">
              <Globe className="w-5 h-5 mr-2" />
              🌍 Market Overview
            </CardTitle>
            <CardDescription>Global domain market intelligence</CardDescription>
          </div>
          <Badge 
            variant="secondary" 
            className={`${getSentimentColor(marketData.marketSentiment)} border-current`}
          >
            {marketData.marketSentiment.toUpperCase()}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Key Metrics Grid */}
        <div className="grid grid-cols-2 gap-3">
          {marketData.metrics.map((metric, index) => (
            <motion.div
              key={metric.label}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: index * 0.1 }}
              className="glass-card p-3 space-y-2"
            >
              <div className="flex items-center justify-between">
                <span className={metric.color}>{metric.icon}</span>
                <div className="flex items-center space-x-1">
                  {getTrendIcon(metric.trend)}
                  <span className={`text-xs font-medium ${
                    metric.change > 0 ? 'text-green-500' : 
                    metric.change < 0 ? 'text-red-500' : 'text-gray-500'
                  }`}>
                    {metric.change > 0 ? '+' : ''}{metric.change}%
                  </span>
                </div>
              </div>
              <div className="text-lg font-bold gradient-text">{metric.value}</div>
              <div className="text-xs text-muted-foreground">{metric.label}</div>
            </motion.div>
          ))}
        </div>

        {/* Hot Categories */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium flex items-center">
            <Zap className="w-4 h-4 mr-2 text-yellow-500" />
            Hottest Categories
          </h4>
          <div className="space-y-2">
            {marketData.categories.map((category, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`glass-card p-3 cursor-pointer transition-all ${
                  selectedCategory === index ? 'ring-2 ring-blue-500/50' : ''
                }`}
                onClick={() => setSelectedCategory(index)}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium">{category.category}</span>
                  <div className="flex items-center space-x-2">
                    <ArrowUpRight className="w-3 h-3 text-green-500" />
                    <span className="text-xs text-green-500">+{category.growth}%</span>
                    <Badge className={`text-xs ${
                      category.hotness > 90 ? 'bg-red-500' :
                      category.hotness > 75 ? 'bg-orange-500' : 'bg-yellow-500'
                    }`}>
                      {category.hotness}°
                    </Badge>
                  </div>
                </div>
                
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <div className="text-muted-foreground">Avg Price</div>
                    <div className="font-medium">{formatCurrency(category.avgPrice)}</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Sales</div>
                    <div className="font-medium">{category.sales}</div>
                  </div>
                </div>
                
                <div className="mt-2 space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="text-muted-foreground">Market Heat</span>
                    <span>{category.hotness}°</span>
                  </div>
                  <Progress value={category.hotness} className="h-1" />
                </div>
                
                {selectedCategory === index && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="mt-3 pt-3 border-t border-white/10"
                  >
                    <div className="text-xs text-muted-foreground mb-2">
                      Popular examples:
                    </div>
                    <div className="flex flex-wrap gap-1">
                      {category.examples.map((example, i) => (
                        <Badge key={i} variant="outline" className="text-xs">
                          {example}
                        </Badge>
                      ))}
                    </div>
                  </motion.div>
                )}
              </motion.div>
            ))}
          </div>
        </div>

        {/* Market Trends */}
        <div className="grid grid-cols-1 gap-3">
          <div className="glass-card p-3">
            <h5 className="text-xs font-medium mb-2 flex items-center text-green-500">
              <TrendingUp className="w-3 h-3 mr-1" />
              Rising Trends
            </h5>
            <div className="flex flex-wrap gap-1">
              {marketData.trends.rising.map((trend, index) => (
                <Badge key={index} variant="secondary" className="text-xs text-green-600 bg-green-100 dark:bg-green-900/20">
                  {trend}
                </Badge>
              ))}
            </div>
          </div>
          
          <div className="glass-card p-3">
            <h5 className="text-xs font-medium mb-2 flex items-center text-blue-500">
              <Eye className="w-3 h-3 mr-1" />
              Emerging Opportunities
            </h5>
            <div className="flex flex-wrap gap-1">
              {marketData.trends.emerging.map((trend, index) => (
                <Badge key={index} variant="secondary" className="text-xs text-blue-600 bg-blue-100 dark:bg-blue-900/20">
                  {trend}
                </Badge>
              ))}
            </div>
          </div>
        </div>

        {/* Market Summary */}
        <div className="glass-card p-3 text-center">
          <div className="text-sm font-medium mb-1">24h Market Summary</div>
          <div className="text-xs text-muted-foreground">
            {marketData.dailyTransactions} transactions • {formatCurrency(marketData.totalMarketValue)} volume
          </div>
          <div className="flex justify-center space-x-4 mt-2 text-xs">
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-green-500 rounded-full" />
              <span className="text-green-500">Active</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
              <span className="text-blue-500">Growing</span>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
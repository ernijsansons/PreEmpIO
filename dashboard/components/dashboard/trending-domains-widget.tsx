"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  Globe, 
  DollarSign,
  Clock,
  Target,
  Zap,
  ArrowUpRight,
  ChevronRight,
  Star,
  Eye,
  Activity,
  Flame
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'

interface TrendingDomain {
  domain: string
  tld: string
  score: number
  price: number
  trend: 'hot' | 'rising' | 'emerging'
  category: string
  viralPotential: number
  aiScore: number
  marketCap: number
  timeframe: string
  keyFactors: string[]
  availability: 'available' | 'auction' | 'premium' | 'taken'
}

interface TrendingDomainsData {
  domains: TrendingDomain[]
  categories: string[]
  totalTracked: number
  newToday: number
}

interface TrendingDomainsWidgetProps {
  onDomainSelect: (domain: string) => void
}

export function TrendingDomainsWidget({ onDomainSelect }: TrendingDomainsWidgetProps) {
  const [domainsData, setDomainsData] = useState<TrendingDomainsData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [selectedCategory, setSelectedCategory] = useState('All')
  const [sortBy, setSortBy] = useState<'score' | 'price' | 'viral'>('score')

  useEffect(() => {
    const loadDomainsData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1200))
      
      const mockData: TrendingDomainsData = {
        totalTracked: 125847,
        newToday: 1247,
        categories: ['All', 'AI/ML', 'Crypto', 'Tech', 'Health', 'Finance'],
        domains: [
          {
            domain: 'quantumai.com',
            tld: '.com',
            score: 98,
            price: 250000,
            trend: 'hot',
            category: 'AI/ML',
            viralPotential: 94,
            aiScore: 96,
            marketCap: 2500000,
            timeframe: '2-4 weeks',
            keyFactors: ['Quantum computing breakthrough', 'Enterprise adoption', 'VC interest'],
            availability: 'available'
          },
          {
            domain: 'neurallabs.ai',
            tld: '.ai',
            score: 96,
            price: 180000,
            trend: 'hot',
            category: 'AI/ML',
            viralPotential: 89,
            aiScore: 98,
            marketCap: 1800000,
            timeframe: '1-3 weeks',
            keyFactors: ['Neural network trends', 'Research publications', 'Tech adoption'],
            availability: 'premium'
          },
          {
            domain: 'defiprotocol.io',
            tld: '.io',
            score: 93,
            price: 150000,
            trend: 'rising',
            category: 'Crypto',
            viralPotential: 87,
            aiScore: 91,
            marketCap: 1500000,
            timeframe: '3-6 weeks',
            keyFactors: ['DeFi evolution', 'Protocol innovations', 'Institutional interest'],
            availability: 'auction'
          },
          {
            domain: 'healthtech.co',
            tld: '.co',
            score: 89,
            price: 75000,
            trend: 'emerging',
            category: 'Health',
            viralPotential: 78,
            aiScore: 85,
            marketCap: 750000,
            timeframe: '6-12 weeks',
            keyFactors: ['Digital health growth', 'Telemedicine expansion', 'AI diagnostics'],
            availability: 'available'
          },
          {
            domain: 'fintech.dev',
            tld: '.dev',
            score: 86,
            price: 120000,
            trend: 'rising',
            category: 'Finance',
            viralPotential: 82,
            aiScore: 88,
            marketCap: 1200000,
            timeframe: '4-8 weeks',
            keyFactors: ['Fintech innovation', 'Developer adoption', 'API ecosystems'],
            availability: 'available'
          },
          {
            domain: 'metaverse.tech',
            tld: '.tech',
            score: 84,
            price: 95000,
            trend: 'emerging',
            category: 'Tech',
            viralPotential: 75,
            aiScore: 83,
            marketCap: 950000,
            timeframe: '8-16 weeks',
            keyFactors: ['VR/AR advancement', 'Gaming evolution', 'Social platforms'],
            availability: 'premium'
          }
        ]
      }
      
      setDomainsData(mockData)
      setIsLoading(false)
    }

    loadDomainsData()
  }, [])

  if (isLoading) {
    return (
      <Card className="glass-card h-full">
        <CardHeader>
          <CardTitle className="text-lg gradient-text flex items-center">
            <TrendingUp className="w-5 h-5 mr-2" />
            🔥 Trending Domains
          </CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center space-y-4">
            <div className="w-12 h-12 mx-auto rounded-full bg-gradient-to-r from-orange-500 to-red-500 flex items-center justify-center animate-pulse">
              <Flame className="w-5 h-5 text-white" />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium">Scanning trending domains...</p>
              <p className="text-xs text-muted-foreground">Real-time analysis</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!domainsData) return null

  const filteredDomains = domainsData.domains.filter(domain => 
    selectedCategory === 'All' || domain.category === selectedCategory
  )

  const sortedDomains = [...filteredDomains].sort((a, b) => {
    switch (sortBy) {
      case 'score': return b.score - a.score
      case 'price': return a.price - b.price
      case 'viral': return b.viralPotential - a.viralPotential
      default: return b.score - a.score
    }
  })

  const formatCurrency = (amount: number) => {
    if (amount >= 1000000) {
      return `$${(amount / 1000000).toFixed(1)}M`
    } else if (amount >= 1000) {
      return `$${(amount / 1000).toFixed(0)}K`
    } else {
      return `$${amount}`
    }
  }

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'hot': return <Flame className="w-3 h-3 text-red-500" />
      case 'rising': return <TrendingUp className="w-3 h-3 text-orange-500" />
      case 'emerging': return <Star className="w-3 h-3 text-yellow-500" />
      default: return <Activity className="w-3 h-3 text-blue-500" />
    }
  }

  const getTrendColor = (trend: string) => {
    switch (trend) {
      case 'hot': return 'text-red-500 bg-red-100 dark:bg-red-900/20'
      case 'rising': return 'text-orange-500 bg-orange-100 dark:bg-orange-900/20'
      case 'emerging': return 'text-yellow-500 bg-yellow-100 dark:bg-yellow-900/20'
      default: return 'text-blue-500 bg-blue-100 dark:bg-blue-900/20'
    }
  }

  const getAvailabilityColor = (availability: string) => {
    switch (availability) {
      case 'available': return 'text-green-500 bg-green-100 dark:bg-green-900/20'
      case 'auction': return 'text-blue-500 bg-blue-100 dark:bg-blue-900/20'
      case 'premium': return 'text-purple-500 bg-purple-100 dark:bg-purple-900/20'
      case 'taken': return 'text-red-500 bg-red-100 dark:bg-red-900/20'
      default: return 'text-gray-500 bg-gray-100 dark:bg-gray-900/20'
    }
  }

  return (
    <Card className="glass-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg gradient-text flex items-center">
              <TrendingUp className="w-5 h-5 mr-2" />
              🔥 Trending Domains
            </CardTitle>
            <CardDescription>
              {domainsData.totalTracked.toLocaleString()} tracked • {domainsData.newToday} new today
            </CardDescription>
          </div>
          <Badge variant="secondary" className="text-sm">
            Live Feed
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Filter and Sort Controls */}
        <div className="flex items-center justify-between">
          <div className="flex flex-wrap gap-1">
            {domainsData.categories.map((category) => (
              <Button
                key={category}
                variant={selectedCategory === category ? "default" : "ghost"}
                size="sm"
                onClick={() => setSelectedCategory(category)}
                className="text-xs h-7"
              >
                {category}
              </Button>
            ))}
          </div>
        </div>

        {/* Sort Options */}
        <div className="flex justify-between items-center">
          <div className="text-xs text-muted-foreground">
            {sortedDomains.length} domains found
          </div>
          <div className="flex gap-1">
            {(['score', 'price', 'viral'] as const).map((sort) => (
              <Button
                key={sort}
                variant={sortBy === sort ? "default" : "ghost"}
                size="sm"
                onClick={() => setSortBy(sort)}
                className="text-xs h-6 px-2"
              >
                {sort === 'score' ? 'Score' : sort === 'price' ? 'Price' : 'Viral'}
              </Button>
            ))}
          </div>
        </div>

        {/* Domain List */}
        <div className="space-y-3 max-h-96 overflow-y-auto">
          {sortedDomains.map((domain, index) => (
            <motion.div
              key={domain.domain}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
              className="glass-card p-3 cursor-pointer hover:bg-white/10 transition-all group"
              onClick={() => onDomainSelect(domain.domain)}
            >
              <div className="flex items-start justify-between mb-2">
                <div className="flex items-center space-x-2">
                  {getTrendIcon(domain.trend)}
                  <div>
                    <div className="text-sm font-medium">{domain.domain}</div>
                    <div className="flex items-center space-x-2 text-xs text-muted-foreground">
                      <span>{domain.category}</span>
                      <span>•</span>
                      <span>{domain.timeframe}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Badge variant="outline" className={getTrendColor(domain.trend)}>
                    {domain.trend.toUpperCase()}
                  </Badge>
                  <ChevronRight className="w-4 h-4 text-muted-foreground group-hover:translate-x-1 transition-transform" />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3 mb-3">
                <div className="text-center">
                  <div className="text-lg font-bold gradient-text">{domain.score}</div>
                  <div className="text-xs text-muted-foreground">AI Score</div>
                </div>
                <div className="text-center">
                  <div className="text-lg font-bold text-green-500">{formatCurrency(domain.price)}</div>
                  <div className="text-xs text-muted-foreground">Est. Price</div>
                </div>
                <div className="text-center">
                  <div className="text-lg font-bold text-purple-500">{domain.viralPotential}%</div>
                  <div className="text-xs text-muted-foreground">Viral Potential</div>
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-muted-foreground">Market Prediction</span>
                  <Badge variant="outline" className={getAvailabilityColor(domain.availability)}>
                    {domain.availability.toUpperCase()}
                  </Badge>
                </div>
                <Progress value={domain.score} className="h-1" />
              </div>

              <div className="mt-2 flex flex-wrap gap-1">
                {domain.keyFactors.slice(0, 2).map((factor, i) => (
                  <Badge key={i} variant="secondary" className="text-xs">
                    {factor}
                  </Badge>
                ))}
                {domain.keyFactors.length > 2 && (
                  <Badge variant="outline" className="text-xs">
                    +{domain.keyFactors.length - 2} more
                  </Badge>
                )}
              </div>
            </motion.div>
          ))}
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-3 gap-3 pt-3 border-t border-white/10">
          <div className="text-center">
            <div className="flex items-center justify-center space-x-1 mb-1">
              <Flame className="w-3 h-3 text-red-500" />
              <span className="text-xs font-medium">Hot</span>
            </div>
            <div className="text-sm font-bold">
              {domainsData.domains.filter(d => d.trend === 'hot').length}
            </div>
          </div>
          <div className="text-center">
            <div className="flex items-center justify-center space-x-1 mb-1">
              <TrendingUp className="w-3 h-3 text-orange-500" />
              <span className="text-xs font-medium">Rising</span>
            </div>
            <div className="text-sm font-bold">
              {domainsData.domains.filter(d => d.trend === 'rising').length}
            </div>
          </div>
          <div className="text-center">
            <div className="flex items-center justify-center space-x-1 mb-1">
              <Star className="w-3 h-3 text-yellow-500" />
              <span className="text-xs font-medium">Emerging</span>
            </div>
            <div className="text-sm font-bold">
              {domainsData.domains.filter(d => d.trend === 'emerging').length}
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
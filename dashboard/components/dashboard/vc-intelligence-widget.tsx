"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  DollarSign, 
  Building, 
  Users,
  ArrowUpRight,
  ArrowDownRight,
  Target,
  Briefcase,
  Zap,
  Globe,
  Eye,
  Calendar
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'

interface VCDeal {
  company: string
  amount: number
  stage: string
  firm: string
  sector: string
  relevanceScore: number
  date: string
}

interface VCTrend {
  sector: string
  funding: number
  growth: number
  deals: number
  hotness: number
  prediction: string
}

interface VCIntelligenceData {
  sector: string
  totalFunding: number
  dealCount: number
  avgDealSize: number
  quarterGrowth: number
  recentDeals: VCDeal[]
  trends: VCTrend[]
  predictions: {
    nextQuarter: string
    keyPlayers: string[]
    emergingThemes: string[]
  }
}

interface VCIntelligenceWidgetProps {
  sector: string
}

export function VCIntelligenceWidget({ sector }: VCIntelligenceWidgetProps) {
  const [vcData, setVcData] = useState<VCIntelligenceData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [selectedTrend, setSelectedTrend] = useState(0)

  useEffect(() => {
    const loadVCData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500))
      
      const mockData: VCIntelligenceData = {
        sector: sector.toUpperCase(),
        totalFunding: 34500000000,
        dealCount: 1247,
        avgDealSize: 27600000,
        quarterGrowth: 43.7,
        recentDeals: [
          {
            company: 'NeuroLink Labs',
            amount: 250000000,
            stage: 'Series C',
            firm: 'Andreessen Horowitz',
            sector: 'AI Infrastructure',
            relevanceScore: 96,
            date: '2 days ago'
          },
          {
            company: 'QuantumBase',
            amount: 150000000,
            stage: 'Series B',
            firm: 'Sequoia Capital',
            sector: 'Quantum Computing',
            relevanceScore: 89,
            date: '5 days ago'
          },
          {
            company: 'SynapseAI',
            amount: 85000000,
            stage: 'Series A',
            firm: 'GV (Google Ventures)',
            sector: 'Neural Networks',
            relevanceScore: 94,
            date: '1 week ago'
          }
        ],
        trends: [
          {
            sector: 'AI Infrastructure',
            funding: 12300000000,
            growth: 67.2,
            deals: 234,
            hotness: 98,
            prediction: 'Explosive growth expected in Q2 2025'
          },
          {
            sector: 'Quantum Computing',
            funding: 5600000000,
            growth: 89.4,
            deals: 87,
            hotness: 94,
            prediction: 'Major breakthrough imminent'
          },
          {
            sector: 'Neural Networks',
            funding: 8900000000,
            growth: 45.1,
            deals: 156,
            hotness: 91,
            prediction: 'Enterprise adoption accelerating'
          }
        ],
        predictions: {
          nextQuarter: 'AI infrastructure funding will surge 200% as enterprises rush to build quantum-ready systems',
          keyPlayers: ['OpenAI', 'Anthropic', 'DeepMind', 'Cerebras', 'SambaNova'],
          emergingThemes: ['Quantum-AI Fusion', 'Edge Computing', 'Neuromorphic Chips', 'AGI Safety']
        }
      }
      
      setVcData(mockData)
      setIsLoading(false)
    }

    loadVCData()
  }, [sector])

  if (isLoading) {
    return (
      <Card className="quantum-card h-full">
        <CardHeader>
          <CardTitle className="text-lg gradient-text flex items-center">
            <Briefcase className="w-5 h-5 mr-2" />
            💼 VC Intelligence
          </CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center space-y-4">
            <div className="quantum-orb w-12 h-12 mx-auto animate-pulse-glow">
              <TrendingUp className="w-5 h-5 text-white" />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium">Analyzing VC movements...</p>
              <p className="text-xs text-muted-foreground">Tracking capital flows</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!vcData) return null

  const formatCurrency = (amount: number) => {
    if (amount >= 1000000000) {
      return `$${(amount / 1000000000).toFixed(1)}B`
    } else if (amount >= 1000000) {
      return `$${(amount / 1000000).toFixed(0)}M`
    } else {
      return `$${(amount / 1000).toFixed(0)}K`
    }
  }

  return (
    <Card className="quantum-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg gradient-text flex items-center">
              <Briefcase className="w-5 h-5 mr-2" />
              💼 VC Intelligence
            </CardTitle>
            <CardDescription>{vcData.sector} Sector Analysis</CardDescription>
          </div>
          <Badge 
            variant="secondary" 
            className={`quantum-badge text-sm font-medium ${
              vcData.quarterGrowth > 50 ? 'text-green-500' : 
              vcData.quarterGrowth > 20 ? 'text-yellow-500' : 'text-red-500'
            }`}
          >
            +{vcData.quarterGrowth}%
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Key Metrics */}
        <div className="grid grid-cols-2 gap-3">
          <div className="glass-card p-4 space-y-2">
            <div className="flex items-center justify-between">
              <DollarSign className="w-5 h-5 text-green-500" />
              <ArrowUpRight className="w-4 h-4 text-green-500" />
            </div>
            <div className="text-xl font-bold gradient-text">
              {formatCurrency(vcData.totalFunding)}
            </div>
            <div className="text-xs text-muted-foreground">Total Funding</div>
          </div>

          <div className="glass-card p-4 space-y-2">
            <div className="flex items-center justify-between">
              <Target className="w-5 h-5 text-blue-500" />
              <span className="text-sm font-medium">{vcData.dealCount}</span>
            </div>
            <div className="text-xl font-bold gradient-text">
              {formatCurrency(vcData.avgDealSize)}
            </div>
            <div className="text-xs text-muted-foreground">Avg Deal Size</div>
          </div>
        </div>

        {/* Recent High-Impact Deals */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium flex items-center">
            <Zap className="w-4 h-4 mr-2 text-yellow-500" />
            Recent High-Impact Deals
          </h4>
          <div className="space-y-2">
            {vcData.recentDeals.map((deal, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="glass-card p-3 space-y-2"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <span className="text-sm font-medium">{deal.company}</span>
                    <Badge variant="outline" className="text-xs">
                      {deal.stage}
                    </Badge>
                  </div>
                  <div className="flex items-center space-x-1">
                    <div className="w-2 h-2 bg-green-500 rounded-full" />
                    <span className="text-xs text-green-500">{deal.relevanceScore}%</span>
                  </div>
                </div>
                
                <div className="grid grid-cols-3 gap-2 text-xs">
                  <div>
                    <div className="text-muted-foreground">Amount</div>
                    <div className="font-medium text-green-500">{formatCurrency(deal.amount)}</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Lead</div>
                    <div className="font-medium">{deal.firm.split(' ')[0]}</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Date</div>
                    <div className="font-medium">{deal.date}</div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Sector Trends */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium flex items-center">
            <TrendingUp className="w-4 h-4 mr-2 text-blue-500" />
            Hottest Subsectors
          </h4>
          <div className="space-y-2">
            {vcData.trends.map((trend, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`glass-card p-3 cursor-pointer transition-all ${
                  selectedTrend === index ? 'ring-2 ring-blue-500/50' : ''
                }`}
                onClick={() => setSelectedTrend(index)}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium">{trend.sector}</span>
                  <div className="flex items-center space-x-2">
                    <div className="flex items-center space-x-1">
                      <ArrowUpRight className="w-3 h-3 text-green-500" />
                      <span className="text-xs text-green-500">+{trend.growth}%</span>
                    </div>
                    <Badge className="text-xs" variant={
                      trend.hotness > 95 ? 'destructive' :
                      trend.hotness > 85 ? 'default' : 'secondary'
                    }>
                      {trend.hotness}° Hot
                    </Badge>
                  </div>
                </div>
                
                <div className="grid grid-cols-2 gap-3 text-xs mb-2">
                  <div>
                    <div className="text-muted-foreground">Funding</div>
                    <div className="font-medium">{formatCurrency(trend.funding)}</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Deals</div>
                    <div className="font-medium">{trend.deals}</div>
                  </div>
                </div>
                
                <div className="space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="text-muted-foreground">Heat Index</span>
                    <span>{trend.hotness}°</span>
                  </div>
                  <Progress value={trend.hotness} className="h-1" />
                </div>
                
                {selectedTrend === index && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="mt-3 pt-3 border-t border-white/10"
                  >
                    <div className="text-xs text-muted-foreground">
                      <Eye className="w-3 h-3 inline mr-1" />
                      {trend.prediction}
                    </div>
                  </motion.div>
                )}
              </motion.div>
            ))}
          </div>
        </div>

        {/* Predictions */}
        <div className="glass-card p-4 space-y-3">
          <h4 className="text-sm font-medium flex items-center">
            <Globe className="w-4 h-4 mr-2 text-purple-500" />
            Next Quarter Prediction
          </h4>
          <p className="text-xs text-muted-foreground">{vcData.predictions.nextQuarter}</p>
          
          <div className="grid grid-cols-1 gap-2">
            <div>
              <div className="text-xs font-medium mb-1">Key Players to Watch</div>
              <div className="flex flex-wrap gap-1">
                {vcData.predictions.keyPlayers.map((player, index) => (
                  <Badge key={index} variant="outline" className="text-xs">
                    {player}
                  </Badge>
                ))}
              </div>
            </div>
            
            <div>
              <div className="text-xs font-medium mb-1">Emerging Themes</div>
              <div className="flex flex-wrap gap-1">
                {vcData.predictions.emergingThemes.map((theme, index) => (
                  <Badge key={index} variant="secondary" className="text-xs">
                    {theme}
                  </Badge>
                ))}
              </div>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
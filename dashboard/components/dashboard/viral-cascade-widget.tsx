"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  Share2, 
  Users, 
  Zap,
  Twitter,
  Linkedin,
  MessageSquare,
  ThumbsUp,
  Eye,
  ArrowUp,
  ArrowDown,
  Activity
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'

interface ViralMetrics {
  platform: string
  icon: React.ReactNode
  currentReach: number
  growthRate: number
  viralCoefficient: number
  timeToViral: string
  engagement: number
  color: string
}

interface ViralCascadeData {
  domain: string
  overallViralScore: number
  peakReachEstimate: number
  platforms: ViralMetrics[]
  cascade: {
    phase: string
    timeframe: string
    expectedReach: number
    confidence: number
  }[]
}

interface ViralCascadeWidgetProps {
  domain: string
}

export function ViralCascadeWidget({ domain }: ViralCascadeWidgetProps) {
  const [viralData, setViralData] = useState<ViralCascadeData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [selectedPhase, setSelectedPhase] = useState(0)

  useEffect(() => {
    const loadViralData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1200))
      
      const mockData: ViralCascadeData = {
        domain,
        overallViralScore: 89,
        peakReachEstimate: 2400000,
        platforms: [
          {
            platform: 'Twitter',
            icon: <Twitter className="w-4 h-4" />,
            currentReach: 45000,
            growthRate: 234,
            viralCoefficient: 1.7,
            timeToViral: '3-5 days',
            engagement: 8.4,
            color: 'text-blue-500'
          },
          {
            platform: 'LinkedIn',
            icon: <Linkedin className="w-4 h-4" />,
            currentReach: 23000,
            growthRate: 156,
            viralCoefficient: 1.3,
            timeToViral: '1-2 weeks',
            engagement: 12.1,
            color: 'text-blue-600'
          },
          {
            platform: 'Reddit',
            icon: <MessageSquare className="w-4 h-4" />,
            currentReach: 67000,
            growthRate: 189,
            viralCoefficient: 2.1,
            timeToViral: '2-4 days',
            engagement: 15.7,
            color: 'text-orange-500'
          }
        ],
        cascade: [
          {
            phase: 'Early Adopters',
            timeframe: '0-2 days',
            expectedReach: 15000,
            confidence: 95
          },
          {
            phase: 'Influencer Pickup',
            timeframe: '2-5 days',
            expectedReach: 150000,
            confidence: 87
          },
          {
            phase: 'Mass Adoption',
            timeframe: '5-14 days',
            expectedReach: 800000,
            confidence: 72
          },
          {
            phase: 'Peak Viral',
            timeframe: '14-30 days',
            expectedReach: 2400000,
            confidence: 58
          }
        ]
      }
      
      setViralData(mockData)
      setIsLoading(false)
    }

    loadViralData()
  }, [domain])

  if (isLoading) {
    return (
      <Card className="neural-card h-full">
        <CardHeader>
          <CardTitle className="text-lg gradient-text flex items-center">
            <Share2 className="w-5 h-5 mr-2" />
            🦠 Viral Cascade Analysis
          </CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center space-y-4">
            <div className="neural-orb w-12 h-12 mx-auto animate-pulse-glow">
              <Activity className="w-5 h-5 text-white" />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium">Analyzing viral potential...</p>
              <p className="text-xs text-muted-foreground">Mapping cascade patterns</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!viralData) return null

  return (
    <Card className="neural-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg gradient-text flex items-center">
              <Share2 className="w-5 h-5 mr-2" />
              🦠 Viral Cascade
            </CardTitle>
            <CardDescription>Spread prediction for {domain}</CardDescription>
          </div>
          <Badge 
            variant="secondary" 
            className="neural-badge text-sm font-medium"
          >
            {viralData.overallViralScore}% Viral Score
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Peak Reach Estimate */}
        <div className="glass-card p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h4 className="text-sm font-medium">Peak Reach Estimate</h4>
            <Eye className="w-4 h-4 text-muted-foreground" />
          </div>
          <div className="text-2xl font-bold gradient-text">
            {(viralData.peakReachEstimate / 1000000).toFixed(1)}M
          </div>
          <div className="text-xs text-muted-foreground">
            Maximum potential audience within 30 days
          </div>
        </div>

        {/* Platform Breakdown */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium">Platform Analysis</h4>
          <div className="space-y-3">
            {viralData.platforms.map((platform, index) => (
              <motion.div
                key={platform.platform}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="glass-card p-3 space-y-2"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <span className={platform.color}>{platform.icon}</span>
                    <span className="text-sm font-medium">{platform.platform}</span>
                  </div>
                  <div className="flex items-center space-x-1 text-xs">
                    <ArrowUp className="w-3 h-3 text-green-500" />
                    <span className="text-green-500">+{platform.growthRate}%</span>
                  </div>
                </div>
                
                <div className="grid grid-cols-3 gap-3 text-xs">
                  <div>
                    <div className="text-muted-foreground">Reach</div>
                    <div className="font-medium">{(platform.currentReach / 1000).toFixed(0)}K</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Viral Coeff</div>
                    <div className="font-medium">{platform.viralCoefficient}x</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Time to Viral</div>
                    <div className="font-medium">{platform.timeToViral}</div>
                  </div>
                </div>
                
                <div className="space-y-1">
                  <div className="flex justify-between text-xs">
                    <span className="text-muted-foreground">Engagement</span>
                    <span>{platform.engagement}%</span>
                  </div>
                  <Progress value={platform.engagement} className="h-1" />
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Cascade Timeline */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium">Cascade Timeline</h4>
          <div className="space-y-2">
            {viralData.cascade.map((phase, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`glass-card p-3 cursor-pointer transition-all ${
                  selectedPhase === index ? 'ring-2 ring-blue-500/50' : ''
                }`}
                onClick={() => setSelectedPhase(index)}
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <div className={`w-2 h-2 rounded-full ${
                      index === 0 ? 'bg-green-500' :
                      index === 1 ? 'bg-yellow-500' :
                      index === 2 ? 'bg-orange-500' : 'bg-red-500'
                    }`} />
                    <span className="text-sm font-medium">{phase.phase}</span>
                  </div>
                  <Badge variant="outline" className="text-xs">
                    {phase.confidence}% confidence
                  </Badge>
                </div>
                
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <div className="text-muted-foreground">Timeframe</div>
                    <div className="font-medium">{phase.timeframe}</div>
                  </div>
                  <div>
                    <div className="text-muted-foreground">Expected Reach</div>
                    <div className="font-medium">
                      {phase.expectedReach >= 1000000 
                        ? `${(phase.expectedReach / 1000000).toFixed(1)}M`
                        : `${(phase.expectedReach / 1000).toFixed(0)}K`
                      }
                    </div>
                  </div>
                </div>
                
                {selectedPhase === index && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="mt-3 pt-3 border-t border-white/10"
                  >
                    <div className="space-y-1">
                      <div className="flex justify-between text-xs">
                        <span className="text-muted-foreground">Probability</span>
                        <span>{phase.confidence}%</span>
                      </div>
                      <Progress value={phase.confidence} className="h-1" />
                    </div>
                  </motion.div>
                )}
              </motion.div>
            ))}
          </div>
        </div>

        {/* Key Indicators */}
        <div className="grid grid-cols-2 gap-3">
          <div className="glass-card p-3 text-center">
            <Users className="w-4 h-4 mx-auto mb-1 text-blue-500" />
            <div className="text-sm font-medium">Influencer</div>
            <div className="text-xs text-muted-foreground">Pickup Rate</div>
            <div className="text-lg font-bold text-blue-500">73%</div>
          </div>
          <div className="glass-card p-3 text-center">
            <Zap className="w-4 h-4 mx-auto mb-1 text-yellow-500" />
            <div className="text-sm font-medium">Viral</div>
            <div className="text-xs text-muted-foreground">Velocity</div>
            <div className="text-lg font-bold text-yellow-500">2.3x</div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
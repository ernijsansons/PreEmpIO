"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Brain, 
  Sparkles, 
  TrendingUp,
  Target,
  Lightbulb,
  Zap,
  MessageSquare,
  ChevronRight,
  Eye,
  Clock,
  Star,
  ArrowUpRight,
  Activity,
  Globe
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'

interface AIInsight {
  id: string
  type: 'prediction' | 'opportunity' | 'warning' | 'trend' | 'strategy'
  title: string
  content: string
  confidence: number
  impact: 'high' | 'medium' | 'low'
  timeframe: string
  relatedDomains: string[]
  actionItems: string[]
  source: string
}

interface AIInsightsData {
  insights: AIInsight[]
  summary: {
    totalInsights: number
    highImpact: number
    avgConfidence: number
    trendsDetected: number
  }
  recommendations: {
    immediate: string[]
    shortTerm: string[]
    longTerm: string[]
  }
}

interface AIInsightsProps {
  domain: string
}

export function AIInsights({ domain }: AIInsightsProps) {
  const [insightsData, setInsightsData] = useState<AIInsightsData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [selectedInsight, setSelectedInsight] = useState<string | null>(null)
  const [conversationMode, setConversationMode] = useState(false)

  useEffect(() => {
    const loadInsightsData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1500))
      
      const mockData: AIInsightsData = {
        summary: {
          totalInsights: 24,
          highImpact: 8,
          avgConfidence: 87,
          trendsDetected: 12
        },
        insights: [
          {
            id: '1',
            type: 'prediction',
            title: 'Quantum AI Convergence Breakthrough Expected',
            content: `Based on analysis of 15,000+ research papers and 500+ patent filings, we predict a major breakthrough in quantum-AI convergence within the next 6-8 months. This will likely trigger massive domain acquisition in the quantum computing space, particularly for domains combining "quantum" with AI-related terms.`,
            confidence: 94,
            impact: 'high',
            timeframe: '6-8 months',
            relatedDomains: ['quantumai.com', 'quantumneural.io', 'qaitech.dev'],
            actionItems: [
              'Acquire quantum-AI hybrid domains immediately',
              'Monitor quantum computing conferences and announcements',
              'Track venture capital movements in quantum AI space'
            ],
            source: 'Neural Trend Analysis Engine'
          },
          {
            id: '2',
            type: 'opportunity',
            title: 'Enterprise AI Infrastructure Gap',
            content: `Our market analysis reveals a significant gap in enterprise AI infrastructure domains. While consumer AI domains are saturated, B2B AI infrastructure domains show 340% growth potential. Companies are desperately seeking brandable domains for their AI platforms.`,
            confidence: 89,
            impact: 'high',
            timeframe: '3-6 months',
            relatedDomains: ['aiinfra.com', 'enterpriseai.io', 'aiplatform.co'],
            actionItems: [
              'Focus on enterprise-focused AI domain acquisition',
              'Target B2B AI infrastructure terminology',
              'Monitor enterprise software company launches'
            ],
            source: 'Market Gap Analysis'
          },
          {
            id: '3',
            type: 'warning',
            title: 'Oversaturation Risk in Generic AI Domains',
            content: `Our predictive models indicate that generic AI domains (simple "ai" + common word combinations) are approaching oversaturation. Market dynamics suggest these will plateau within 2-3 months, while specialized AI domains will continue growing.`,
            confidence: 82,
            impact: 'medium',
            timeframe: '2-3 months',
            relatedDomains: ['aitools.com', 'aiapp.io', 'aiservice.co'],
            actionItems: [
              'Avoid generic AI domain investments',
              'Focus on specialized AI niches',
              'Consider selling generic AI domains if held'
            ],
            source: 'Saturation Detection Algorithm'
          },
          {
            id: '4',
            type: 'trend',
            title: 'Neuromorphic Computing Rising Fast',
            content: `Social signal analysis shows neuromorphic computing mentions increasing 890% month-over-month. This represents an early-stage trend with massive potential before mainstream adoption. Intel and IBM are leading research efforts.`,
            confidence: 91,
            impact: 'high',
            timeframe: '8-12 months',
            relatedDomains: ['neuromorphic.ai', 'brainchip.io', 'neuralcompute.dev'],
            actionItems: [
              'Acquire neuromorphic-related domains',
              'Monitor neuromorphic research publications',
              'Track Intel and IBM neuromorphic announcements'
            ],
            source: 'Social Signal Detection'
          },
          {
            id: '5',
            type: 'strategy',
            title: 'Geographic AI Domain Strategy',
            content: `Analysis of global AI adoption rates suggests that Asian markets (.ai, .tech) will see 2.3x faster growth than Western markets over the next 12 months. Consider geographic domain strategies for maximum ROI.`,
            confidence: 85,
            impact: 'medium',
            timeframe: '12-18 months',
            relatedDomains: ['aiasia.tech', 'chinaai.co', 'singaporeai.io'],
            actionItems: [
              'Research geographic AI market trends',
              'Consider international domain registrations',
              'Monitor Asian AI company launches'
            ],
            source: 'Geographic Trend Analyzer'
          }
        ],
        recommendations: {
          immediate: [
            'Acquire quantum-AI hybrid domains (next 48 hours)',
            'Set up alerts for neuromorphic computing news',
            'Review current generic AI domain portfolio'
          ],
          shortTerm: [
            'Focus on enterprise AI infrastructure domains',
            'Monitor Q2 2025 AI conferences for trend signals',
            'Diversify into specialized AI niches'
          ],
          longTerm: [
            'Develop geographic expansion strategy',
            'Build domain portfolio around emerging AI paradigms',
            'Create automated trend-to-domain mapping system'
          ]
        }
      }
      
      setInsightsData(mockData)
      setIsLoading(false)
    }

    loadInsightsData()
  }, [domain])

  if (isLoading) {
    return (
      <Card className="glass-card h-full">
        <CardHeader>
          <CardTitle className="text-lg gradient-text flex items-center">
            <Brain className="w-5 h-5 mr-2" />
            🧠 AI Insights
          </CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center space-y-4">
            <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-r from-purple-500 to-pink-500 flex items-center justify-center animate-pulse">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium">AI analyzing market intelligence...</p>
              <p className="text-xs text-muted-foreground">Processing insights for {domain}</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!insightsData) return null

  const getInsightIcon = (type: string) => {
    switch (type) {
      case 'prediction': return <Eye className="w-4 h-4 text-purple-500" />
      case 'opportunity': return <Target className="w-4 h-4 text-green-500" />
      case 'warning': return <Lightbulb className="w-4 h-4 text-yellow-500" />
      case 'trend': return <TrendingUp className="w-4 h-4 text-blue-500" />
      case 'strategy': return <Star className="w-4 h-4 text-orange-500" />
      default: return <Sparkles className="w-4 h-4 text-purple-500" />
    }
  }

  const getImpactColor = (impact: string) => {
    switch (impact) {
      case 'high': return 'text-red-500 bg-red-100 dark:bg-red-900/20'
      case 'medium': return 'text-yellow-500 bg-yellow-100 dark:bg-yellow-900/20'
      case 'low': return 'text-green-500 bg-green-100 dark:bg-green-900/20'
      default: return 'text-gray-500 bg-gray-100 dark:bg-gray-900/20'
    }
  }

  return (
    <Card className="glass-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg gradient-text flex items-center">
              <Brain className="w-5 h-5 mr-2" />
              🧠 AI Insights
            </CardTitle>
            <CardDescription>
              Advanced market intelligence for {domain}
            </CardDescription>
          </div>
          <div className="flex items-center space-x-2">
            <Button
              variant={conversationMode ? "default" : "ghost"}
              size="sm"
              onClick={() => setConversationMode(!conversationMode)}
            >
              <MessageSquare className="w-4 h-4 mr-1" />
              Chat
            </Button>
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Summary Stats */}
        <div className="grid grid-cols-4 gap-4">
          <div className="glass-card p-3 text-center">
            <div className="text-lg font-bold gradient-text">{insightsData.summary.totalInsights}</div>
            <div className="text-xs text-muted-foreground">Total Insights</div>
          </div>
          <div className="glass-card p-3 text-center">
            <div className="text-lg font-bold text-red-500">{insightsData.summary.highImpact}</div>
            <div className="text-xs text-muted-foreground">High Impact</div>
          </div>
          <div className="glass-card p-3 text-center">
            <div className="text-lg font-bold text-green-500">{insightsData.summary.avgConfidence}%</div>
            <div className="text-xs text-muted-foreground">Avg Confidence</div>
          </div>
          <div className="glass-card p-3 text-center">
            <div className="text-lg font-bold text-blue-500">{insightsData.summary.trendsDetected}</div>
            <div className="text-xs text-muted-foreground">Trends Found</div>
          </div>
        </div>

        {/* Main Insights */}
        <div className="space-y-4">
          <h4 className="text-sm font-medium flex items-center">
            <Sparkles className="w-4 h-4 mr-2 text-purple-500" />
            Strategic Insights
          </h4>
          
          <div className="space-y-3 max-h-80 overflow-y-auto">
            {insightsData.insights.map((insight, index) => (
              <motion.div
                key={insight.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`glass-card p-4 cursor-pointer transition-all ${
                  selectedInsight === insight.id ? 'ring-2 ring-purple-500/50' : ''
                }`}
                onClick={() => setSelectedInsight(selectedInsight === insight.id ? null : insight.id)}
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-start space-x-3 flex-1">
                    {getInsightIcon(insight.type)}
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <h5 className="text-sm font-medium">{insight.title}</h5>
                        <Badge variant="outline" className={getImpactColor(insight.impact)}>
                          {insight.impact.toUpperCase()}
                        </Badge>
                      </div>
                      <div className="text-xs text-muted-foreground mb-2">
                        {insight.source} • {insight.timeframe}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="text-xs font-medium">{insight.confidence}%</div>
                    <ChevronRight className={`w-4 h-4 text-muted-foreground transition-transform ${
                      selectedInsight === insight.id ? 'rotate-90' : ''
                    }`} />
                  </div>
                </div>

                <div className="space-y-1 mb-3">
                  <div className="flex justify-between text-xs">
                    <span className="text-muted-foreground">Confidence</span>
                    <span>{insight.confidence}%</span>
                  </div>
                  <Progress value={insight.confidence} className="h-1" />
                </div>

                {selectedInsight === insight.id && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    className="space-y-4 pt-4 border-t border-white/10"
                  >
                    <p className="text-sm text-muted-foreground">{insight.content}</p>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <h6 className="text-xs font-medium mb-2">Related Domains</h6>
                        <div className="flex flex-wrap gap-1">
                          {insight.relatedDomains.map((domain, i) => (
                            <Badge key={i} variant="secondary" className="text-xs">
                              {domain}
                            </Badge>
                          ))}
                        </div>
                      </div>
                      
                      <div>
                        <h6 className="text-xs font-medium mb-2">Action Items</h6>
                        <div className="space-y-1">
                          {insight.actionItems.slice(0, 2).map((action, i) => (
                            <div key={i} className="text-xs text-muted-foreground flex items-start">
                              <ArrowUpRight className="w-3 h-3 mr-1 mt-0.5 text-blue-500" />
                              {action}
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
              </motion.div>
            ))}
          </div>
        </div>

        {/* Recommendations */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium flex items-center">
            <Target className="w-4 h-4 mr-2 text-green-500" />
            AI Recommendations
          </h4>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="glass-card p-3">
              <h6 className="text-xs font-medium text-red-500 mb-2 flex items-center">
                <Clock className="w-3 h-3 mr-1" />
                Immediate (24h)
              </h6>
              <div className="space-y-1">
                {insightsData.recommendations.immediate.map((rec, i) => (
                  <div key={i} className="text-xs text-muted-foreground">• {rec}</div>
                ))}
              </div>
            </div>
            
            <div className="glass-card p-3">
              <h6 className="text-xs font-medium text-yellow-500 mb-2 flex items-center">
                <Activity className="w-3 h-3 mr-1" />
                Short-term (1-3mo)
              </h6>
              <div className="space-y-1">
                {insightsData.recommendations.shortTerm.map((rec, i) => (
                  <div key={i} className="text-xs text-muted-foreground">• {rec}</div>
                ))}
              </div>
            </div>
            
            <div className="glass-card p-3">
              <h6 className="text-xs font-medium text-blue-500 mb-2 flex items-center">
                <Globe className="w-3 h-3 mr-1" />
                Long-term (6-12mo)
              </h6>
              <div className="space-y-1">
                {insightsData.recommendations.longTerm.map((rec, i) => (
                  <div key={i} className="text-xs text-muted-foreground">• {rec}</div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Conversation Mode */}
        {conversationMode && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="glass-card p-4 space-y-3"
          >
            <div className="flex items-center space-x-2 mb-3">
              <MessageSquare className="w-4 h-4 text-purple-500" />
              <span className="text-sm font-medium">AI Assistant</span>
              <Badge variant="secondary" className="text-xs">Online</Badge>
            </div>
            
            <div className="space-y-2 text-sm">
              <div className="text-muted-foreground">
                💬 Ask me anything about domain investment strategies, market trends, or specific insights...
              </div>
              <div className="flex flex-wrap gap-2 mt-2">
                <Button variant="outline" size="sm" className="text-xs h-7">
                  "What domains should I buy today?"
                </Button>
                <Button variant="outline" size="sm" className="text-xs h-7">
                  "Explain the quantum AI trend"
                </Button>
                <Button variant="outline" size="sm" className="text-xs h-7">
                  "Portfolio optimization tips"
                </Button>
              </div>
            </div>
          </motion.div>
        )}
      </CardContent>
    </Card>
  )
}
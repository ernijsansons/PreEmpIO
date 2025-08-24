"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Brain, 
  Zap, 
  TrendingUp, 
  DollarSign,
  Calendar,
  Target,
  Sparkles,
  ChevronUp,
  ChevronDown,
  Activity,
  Layers
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'

interface CrystalBallPrediction {
  domain: string
  confidence: number
  timeframe: string
  prediction: string
  marketValue: number
  trendScore: number
  factors: string[]
  riskLevel: 'low' | 'medium' | 'high'
  opportunity: string
}

interface CrystalBallWidgetProps {
  domain: string
  onDomainChange: (domain: string) => void
}

export function CrystalBallWidget({ domain, onDomainChange }: CrystalBallWidgetProps) {
  const [inputDomain, setInputDomain] = useState(domain)
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [prediction, setPrediction] = useState<CrystalBallPrediction | null>(null)
  const [expanded, setExpanded] = useState(false)

  const analyzeDomain = async () => {
    setIsAnalyzing(true)
    
    // Simulate API call with advanced prediction
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    const predictions: CrystalBallPrediction[] = [
      {
        domain: inputDomain,
        confidence: 94,
        timeframe: "6-12 months",
        prediction: "Exponential growth expected due to AI revolution convergence",
        marketValue: 250000,
        trendScore: 98,
        factors: [
          "Quantum computing breakthrough indicators",
          "VC funding surge in AI infrastructure",
          "Enterprise adoption acceleration",
          "Regulatory framework development",
          "Social media viral potential"
        ],
        riskLevel: 'low',
        opportunity: "Prime acquisition window before mainstream recognition"
      },
      {
        domain: "neurallabs.ai",
        confidence: 87,
        timeframe: "3-6 months",
        prediction: "Strong upward trajectory with neural network focus",
        marketValue: 180000,
        trendScore: 92,
        factors: [
          "Deep learning market expansion",
          "Academic research citations rising",
          "Patent filing activity",
          "Industry partnership signals"
        ],
        riskLevel: 'low',
        opportunity: "Emerging technology leader potential"
      }
    ]
    
    const randomPrediction = predictions[Math.floor(Math.random() * predictions.length)]
    setPrediction(randomPrediction)
    setIsAnalyzing(false)
    onDomainChange(inputDomain)
  }

  useEffect(() => {
    if (domain !== inputDomain) {
      setInputDomain(domain)
      analyzeDomain()
    }
  }, [domain])

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return 'text-green-500'
      case 'medium': return 'text-yellow-500'
      case 'high': return 'text-red-500'
      default: return 'text-gray-500'
    }
  }

  return (
    <Card className="crystal-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="crystal-orb w-10 h-10 flex items-center justify-center">
              <Brain className="w-5 h-5 text-white" />
            </div>
            <div>
              <CardTitle className="text-xl gradient-text">🔮 Crystal Ball Predictions</CardTitle>
              <CardDescription>Quantum-powered domain foresight</CardDescription>
            </div>
          </div>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setExpanded(!expanded)}
            className="cursor-glow"
          >
            {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </Button>
        </div>
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Domain Input */}
        <div className="flex space-x-2">
          <Input
            placeholder="Enter domain to analyze..."
            value={inputDomain}
            onChange={(e) => setInputDomain(e.target.value)}
            className="glass-card"
            onKeyPress={(e) => e.key === 'Enter' && analyzeDomain()}
          />
          <Button 
            onClick={analyzeDomain}
            disabled={isAnalyzing}
            className="crystal-button"
          >
            {isAnalyzing ? (
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : (
              <Zap className="w-4 h-4" />
            )}
          </Button>
        </div>

        {/* Analysis State */}
        {isAnalyzing && (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="text-center py-8 space-y-4"
          >
            <div className="crystal-orb w-16 h-16 mx-auto animate-pulse-glow">
              <div className="w-full h-full flex items-center justify-center">
                <Sparkles className="w-6 h-6 text-white animate-pulse" />
              </div>
            </div>
            <div className="space-y-2">
              <p className="text-sm font-medium">Quantum Analysis in Progress...</p>
              <div className="space-y-1 text-xs text-muted-foreground">
                <div className="animate-pulse">🧠 Neural networks processing...</div>
                <div className="animate-pulse animation-delay-500">🔬 Scanning market signals...</div>
                <div className="animate-pulse animation-delay-1000">⚡ Predicting future trends...</div>
              </div>
            </div>
          </motion.div>
        )}

        {/* Prediction Results */}
        {prediction && !isAnalyzing && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="space-y-6"
          >
            {/* Main Prediction */}
            <div className="glass-card p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold gradient-text">{prediction.domain}</h3>
                <Badge className={getRiskColor(prediction.riskLevel)}>
                  {prediction.riskLevel.toUpperCase()} RISK
                </Badge>
              </div>
              
              <p className="text-sm text-muted-foreground">{prediction.prediction}</p>
              
              {/* Key Metrics */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground">Confidence</span>
                    <span className="font-medium">{prediction.confidence}%</span>
                  </div>
                  <Progress value={prediction.confidence} className="h-2" />
                </div>
                
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-muted-foreground">Trend Score</span>
                    <span className="font-medium">{prediction.trendScore}%</span>
                  </div>
                  <Progress value={prediction.trendScore} className="h-2" />
                </div>
              </div>

              {/* Value & Timeframe */}
              <div className="grid grid-cols-2 gap-4 pt-2">
                <div className="flex items-center space-x-2">
                  <DollarSign className="w-4 h-4 text-green-500" />
                  <div>
                    <div className="text-sm font-medium">${prediction.marketValue.toLocaleString()}</div>
                    <div className="text-xs text-muted-foreground">Predicted Value</div>
                  </div>
                </div>
                
                <div className="flex items-center space-x-2">
                  <Calendar className="w-4 h-4 text-blue-500" />
                  <div>
                    <div className="text-sm font-medium">{prediction.timeframe}</div>
                    <div className="text-xs text-muted-foreground">Timeframe</div>
                  </div>
                </div>
              </div>
            </div>

            {/* Opportunity Insight */}
            <div className="glass-card p-4 border border-yellow-500/20 bg-yellow-500/5">
              <div className="flex items-start space-x-3">
                <Target className="w-5 h-5 text-yellow-500 mt-0.5" />
                <div>
                  <h4 className="text-sm font-medium text-yellow-700 dark:text-yellow-300">Strategic Opportunity</h4>
                  <p className="text-xs text-yellow-600 dark:text-yellow-400 mt-1">{prediction.opportunity}</p>
                </div>
              </div>
            </div>

            {/* Detailed Factors (Expandable) */}
            {expanded && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                className="space-y-4"
              >
                <div className="glass-card p-4">
                  <h4 className="text-sm font-medium mb-3 flex items-center">
                    <Layers className="w-4 h-4 mr-2" />
                    Prediction Factors
                  </h4>
                  <div className="space-y-2">
                    {prediction.factors.map((factor, index) => (
                      <div key={index} className="flex items-center space-x-2 text-xs">
                        <div className="w-1.5 h-1.5 bg-blue-500 rounded-full" />
                        <span className="text-muted-foreground">{factor}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-2 text-center">
                  <div className="glass-card p-3">
                    <Activity className="w-4 h-4 mx-auto mb-1 text-green-500" />
                    <div className="text-xs font-medium">Real-time</div>
                    <div className="text-xs text-muted-foreground">Analysis</div>
                  </div>
                  <div className="glass-card p-3">
                    <Brain className="w-4 h-4 mx-auto mb-1 text-blue-500" />
                    <div className="text-xs font-medium">Neural</div>
                    <div className="text-xs text-muted-foreground">Prediction</div>
                  </div>
                  <div className="glass-card p-3">
                    <Sparkles className="w-4 h-4 mx-auto mb-1 text-purple-500" />
                    <div className="text-xs font-medium">Quantum</div>
                    <div className="text-xs text-muted-foreground">Foresight</div>
                  </div>
                </div>
              </motion.div>
            )}
          </motion.div>
        )}

        {/* Initial State */}
        {!prediction && !isAnalyzing && (
          <div className="text-center py-8 space-y-4">
            <div className="crystal-orb w-16 h-16 mx-auto">
              <div className="w-full h-full flex items-center justify-center">
                <Brain className="w-6 h-6 text-white" />
              </div>
            </div>
            <div>
              <p className="text-sm font-medium">Enter a domain to reveal its future</p>
              <p className="text-xs text-muted-foreground">Advanced AI will predict trends 6-12 months ahead</p>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
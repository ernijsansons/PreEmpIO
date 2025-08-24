"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  TrendingUp, 
  Globe, 
  DollarSign,
  Activity,
  Zap,
  Target,
  Users,
  Clock,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
  Brain,
  Eye,
  Star
} from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'

interface Stat {
  label: string
  value: string
  change: number
  trend: 'up' | 'down' | 'neutral'
  icon: React.ReactNode
  color: string
  description: string
}

interface StatsOverviewData {
  stats: Stat[]
  systemHealth: {
    aiSystems: number
    dataFeeds: number
    predictions: number
    accuracy: number
  }
}

export function StatsOverview() {
  const [statsData, setStatsData] = useState<StatsOverviewData | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const loadStatsData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 800))
      
      const mockData: StatsOverviewData = {
        stats: [
          {
            label: 'Total Predictions',
            value: '10,247',
            change: 24.5,
            trend: 'up',
            icon: <Brain className="w-5 h-5" />,
            color: 'text-blue-500',
            description: 'AI-generated domain predictions'
          },
          {
            label: 'Success Rate',
            value: '94.7%',
            change: 8.2,
            trend: 'up',
            icon: <Target className="w-5 h-5" />,
            color: 'text-green-500',
            description: 'Prediction accuracy rate'
          },
          {
            label: 'Market Value',
            value: '$2.4B',
            change: 15.7,
            trend: 'up',
            icon: <DollarSign className="w-5 h-5" />,
            color: 'text-green-500',
            description: 'Total tracked domain value'
          },
          {
            label: 'Daily Scans',
            value: '125K',
            change: 12.3,
            trend: 'up',
            icon: <Activity className="w-5 h-5" />,
            color: 'text-blue-500',
            description: 'Domains analyzed per day'
          },
          {
            label: 'Viral Predictions',
            value: '1,892',
            change: 67.8,
            trend: 'up',
            icon: <Zap className="w-5 h-5" />,
            color: 'text-yellow-500',
            description: 'High viral potential domains'
          },
          {
            label: 'Watch List',
            value: '45.2K',
            change: 5.4,
            trend: 'up',
            icon: <Eye className="w-5 h-5" />,
            color: 'text-purple-500',
            description: 'Domains being monitored'
          }
        ],
        systemHealth: {
          aiSystems: 98,
          dataFeeds: 96,
          predictions: 94,
          accuracy: 97
        }
      }
      
      setStatsData(mockData)
      setIsLoading(false)
    }

    loadStatsData()
  }, [])

  if (isLoading) {
    return (
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {Array.from({ length: 6 }).map((_, index) => (
          <Card key={index} className="glass-card">
            <CardContent className="p-6">
              <div className="animate-pulse">
                <div className="w-8 h-8 bg-gray-300 dark:bg-gray-700 rounded mb-4"></div>
                <div className="h-6 bg-gray-300 dark:bg-gray-700 rounded mb-2"></div>
                <div className="h-4 bg-gray-300 dark:bg-gray-700 rounded"></div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    )
  }

  if (!statsData) return null

  const getTrendIcon = (trend: 'up' | 'down' | 'neutral') => {
    switch (trend) {
      case 'up': return <ArrowUpRight className="w-3 h-3 text-green-500" />
      case 'down': return <ArrowDownRight className="w-3 h-3 text-red-500" />
      case 'neutral': return <Minus className="w-3 h-3 text-gray-500" />
    }
  }

  const getTrendColor = (change: number) => {
    if (change > 0) return 'text-green-500'
    if (change < 0) return 'text-red-500'
    return 'text-gray-500'
  }

  return (
    <div className="space-y-6">
      {/* Main Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
        {statsData.stats.map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
          >
            <Card className="glass-card hover:scale-105 transition-transform cursor-pointer">
              <CardContent className="p-6 space-y-4">
                <div className="flex items-center justify-between">
                  <span className={stat.color}>{stat.icon}</span>
                  <div className="flex items-center space-x-1">
                    {getTrendIcon(stat.trend)}
                    <span className={`text-xs font-medium ${getTrendColor(stat.change)}`}>
                      {stat.change > 0 ? '+' : ''}{stat.change}%
                    </span>
                  </div>
                </div>
                
                <div>
                  <div className="text-2xl font-bold gradient-text">{stat.value}</div>
                  <div className="text-sm font-medium text-muted-foreground">{stat.label}</div>
                  <div className="text-xs text-muted-foreground mt-1">{stat.description}</div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* System Health Dashboard */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6 }}
      >
        <Card className="glass-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h3 className="text-lg font-semibold gradient-text">System Health</h3>
                <p className="text-sm text-muted-foreground">Real-time monitoring of AI systems</p>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm font-medium text-green-500">All Systems Operational</span>
              </div>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Brain className="w-4 h-4 text-blue-500" />
                    <span className="text-sm font-medium">AI Systems</span>
                  </div>
                  <span className="text-sm font-bold">{statsData.systemHealth.aiSystems}%</span>
                </div>
                <Progress value={statsData.systemHealth.aiSystems} className="h-2" />
                <div className="text-xs text-muted-foreground">Neural networks online</div>
              </div>

              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Activity className="w-4 h-4 text-green-500" />
                    <span className="text-sm font-medium">Data Feeds</span>
                  </div>
                  <span className="text-sm font-bold">{statsData.systemHealth.dataFeeds}%</span>
                </div>
                <Progress value={statsData.systemHealth.dataFeeds} className="h-2" />
                <div className="text-xs text-muted-foreground">Real-time sources active</div>
              </div>

              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Zap className="w-4 h-4 text-yellow-500" />
                    <span className="text-sm font-medium">Predictions</span>
                  </div>
                  <span className="text-sm font-bold">{statsData.systemHealth.predictions}%</span>
                </div>
                <Progress value={statsData.systemHealth.predictions} className="h-2" />
                <div className="text-xs text-muted-foreground">Generation pipeline</div>
              </div>

              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Target className="w-4 h-4 text-purple-500" />
                    <span className="text-sm font-medium">Accuracy</span>
                  </div>
                  <span className="text-sm font-bold">{statsData.systemHealth.accuracy}%</span>
                </div>
                <Progress value={statsData.systemHealth.accuracy} className="h-2" />
                <div className="text-xs text-muted-foreground">Prediction accuracy</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>

      {/* Quick Actions */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.8 }}
        className="grid grid-cols-2 md:grid-cols-4 gap-4"
      >
        <Card className="glass-card cursor-pointer hover:scale-105 transition-transform">
          <CardContent className="p-4 text-center space-y-2">
            <Globe className="w-6 h-6 mx-auto text-blue-500" />
            <div className="text-sm font-medium">Domain Search</div>
            <div className="text-xs text-muted-foreground">Find new opportunities</div>
          </CardContent>
        </Card>

        <Card className="glass-card cursor-pointer hover:scale-105 transition-transform">
          <CardContent className="p-4 text-center space-y-2">
            <TrendingUp className="w-6 h-6 mx-auto text-green-500" />
            <div className="text-sm font-medium">Trend Analysis</div>
            <div className="text-xs text-muted-foreground">Market intelligence</div>
          </CardContent>
        </Card>

        <Card className="glass-card cursor-pointer hover:scale-105 transition-transform">
          <CardContent className="p-4 text-center space-y-2">
            <Star className="w-6 h-6 mx-auto text-yellow-500" />
            <div className="text-sm font-medium">Portfolio</div>
            <div className="text-xs text-muted-foreground">Manage holdings</div>
          </CardContent>
        </Card>

        <Card className="glass-card cursor-pointer hover:scale-105 transition-transform">
          <CardContent className="p-4 text-center space-y-2">
            <Users className="w-6 h-6 mx-auto text-purple-500" />
            <div className="text-sm font-medium">Alerts</div>
            <div className="text-xs text-muted-foreground">Real-time notifications</div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
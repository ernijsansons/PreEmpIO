"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Bell, 
  AlertTriangle, 
  TrendingUp,
  DollarSign,
  Clock,
  Eye,
  Target,
  Zap,
  CheckCircle,
  X,
  Filter,
  Settings
} from 'lucide-react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'

interface Alert {
  id: string
  type: 'price' | 'trend' | 'availability' | 'viral' | 'vc' | 'system'
  priority: 'high' | 'medium' | 'low'
  title: string
  description: string
  domain?: string
  value?: number
  timestamp: Date
  isRead: boolean
  action?: string
}

interface AlertsPanelData {
  alerts: Alert[]
  unreadCount: number
  categories: string[]
}

export function AlertsPanel() {
  const [alertsData, setAlertsData] = useState<AlertsPanelData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [filter, setFilter] = useState<'all' | 'unread' | 'high'>('unread')
  const [selectedCategory, setSelectedCategory] = useState('all')

  useEffect(() => {
    const loadAlertsData = async () => {
      setIsLoading(true)
      
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 600))
      
      const mockData: AlertsPanelData = {
        unreadCount: 7,
        categories: ['all', 'price', 'trend', 'availability', 'viral', 'vc', 'system'],
        alerts: [
          {
            id: '1',
            type: 'price',
            priority: 'high',
            title: 'Price Drop Alert',
            description: 'quantumai.com dropped 15% below target price',
            domain: 'quantumai.com',
            value: 212500,
            timestamp: new Date(Date.now() - 1000 * 60 * 15), // 15 minutes ago
            isRead: false,
            action: 'Review Purchase'
          },
          {
            id: '2',
            type: 'viral',
            priority: 'high',
            title: 'Viral Cascade Detected',
            description: 'neurallabs.ai showing exponential social growth',
            domain: 'neurallabs.ai',
            timestamp: new Date(Date.now() - 1000 * 60 * 30), // 30 minutes ago
            isRead: false,
            action: 'Analyze Trend'
          },
          {
            id: '3',
            type: 'availability',
            priority: 'medium',
            title: 'Domain Available',
            description: 'defiprotocol.co just became available for registration',
            domain: 'defiprotocol.co',
            timestamp: new Date(Date.now() - 1000 * 60 * 45), // 45 minutes ago
            isRead: false,
            action: 'Register Now'
          },
          {
            id: '4',
            type: 'vc',
            priority: 'high',
            title: 'VC Movement Alert',
            description: 'Andreessen Horowitz invested $250M in AI infrastructure',
            timestamp: new Date(Date.now() - 1000 * 60 * 60), // 1 hour ago
            isRead: false,
            action: 'View Details'
          },
          {
            id: '5',
            type: 'trend',
            priority: 'medium',
            title: 'Emerging Trend',
            description: 'Quantum computing mentions up 340% this week',
            timestamp: new Date(Date.now() - 1000 * 60 * 90), // 1.5 hours ago
            isRead: true,
            action: 'Explore Domains'
          },
          {
            id: '6',
            type: 'system',
            priority: 'low',
            title: 'System Update',
            description: 'Crystal Ball prediction engine updated to v2.4',
            timestamp: new Date(Date.now() - 1000 * 60 * 120), // 2 hours ago
            isRead: false,
            action: 'View Changelog'
          },
          {
            id: '7',
            type: 'price',
            priority: 'medium',
            title: 'Market Movement',
            description: 'AI domain category up 23% in last 24h',
            timestamp: new Date(Date.now() - 1000 * 60 * 180), // 3 hours ago
            isRead: true,
            action: 'View Report'
          }
        ]
      }
      
      setAlertsData(mockData)
      setIsLoading(false)
    }

    loadAlertsData()
  }, [])

  const markAsRead = (alertId: string) => {
    if (!alertsData) return
    
    setAlertsData(prev => ({
      ...prev!,
      alerts: prev!.alerts.map(alert =>
        alert.id === alertId ? { ...alert, isRead: true } : alert
      ),
      unreadCount: prev!.unreadCount - 1
    }))
  }

  const dismissAlert = (alertId: string) => {
    if (!alertsData) return
    
    setAlertsData(prev => ({
      ...prev!,
      alerts: prev!.alerts.filter(alert => alert.id !== alertId),
      unreadCount: prev!.alerts.find(a => a.id === alertId)?.isRead ? prev!.unreadCount : prev!.unreadCount - 1
    }))
  }

  if (isLoading) {
    return (
      <Card className="glass-card h-full">
        <CardHeader>
          <CardTitle className="text-lg gradient-text flex items-center">
            <Bell className="w-5 h-5 mr-2" />
            🔔 Alerts
          </CardTitle>
        </CardHeader>
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center space-y-4">
            <div className="w-12 h-12 mx-auto rounded-full bg-gradient-to-r from-blue-500 to-purple-500 flex items-center justify-center animate-pulse">
              <Bell className="w-5 h-5 text-white" />
            </div>
            <div className="space-y-1">
              <p className="text-sm font-medium">Loading alerts...</p>
              <p className="text-xs text-muted-foreground">Checking notifications</p>
            </div>
          </div>
        </CardContent>
      </Card>
    )
  }

  if (!alertsData) return null

  const filteredAlerts = alertsData.alerts.filter(alert => {
    if (filter === 'unread' && alert.isRead) return false
    if (filter === 'high' && alert.priority !== 'high') return false
    if (selectedCategory !== 'all' && alert.type !== selectedCategory) return false
    return true
  })

  const getAlertIcon = (type: string) => {
    switch (type) {
      case 'price': return <DollarSign className="w-4 h-4 text-green-500" />
      case 'trend': return <TrendingUp className="w-4 h-4 text-blue-500" />
      case 'availability': return <Eye className="w-4 h-4 text-purple-500" />
      case 'viral': return <Zap className="w-4 h-4 text-yellow-500" />
      case 'vc': return <Target className="w-4 h-4 text-orange-500" />
      case 'system': return <Settings className="w-4 h-4 text-gray-500" />
      default: return <Bell className="w-4 h-4 text-blue-500" />
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high': return 'text-red-500 bg-red-100 dark:bg-red-900/20'
      case 'medium': return 'text-yellow-500 bg-yellow-100 dark:bg-yellow-900/20'
      case 'low': return 'text-green-500 bg-green-100 dark:bg-green-900/20'
      default: return 'text-gray-500 bg-gray-100 dark:bg-gray-900/20'
    }
  }

  const formatTimestamp = (timestamp: Date) => {
    const now = new Date()
    const diff = now.getTime() - timestamp.getTime()
    const minutes = Math.floor(diff / (1000 * 60))
    const hours = Math.floor(diff / (1000 * 60 * 60))
    
    if (minutes < 60) {
      return `${minutes}m ago`
    } else {
      return `${hours}h ago`
    }
  }

  const formatCurrency = (amount: number) => {
    if (amount >= 1000000) {
      return `$${(amount / 1000000).toFixed(1)}M`
    } else if (amount >= 1000) {
      return `$${(amount / 1000).toFixed(0)}K`
    } else {
      return `$${amount}`
    }
  }

  return (
    <Card className="glass-card h-full overflow-hidden">
      <CardHeader className="pb-4">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg gradient-text flex items-center">
              <Bell className="w-5 h-5 mr-2" />
              🔔 Alerts
            </CardTitle>
            <CardDescription>Real-time notifications</CardDescription>
          </div>
          <div className="flex items-center space-x-2">
            {alertsData.unreadCount > 0 && (
              <Badge className="bg-red-500 text-white">
                {alertsData.unreadCount}
              </Badge>
            )}
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Filter Controls */}
        <div className="flex items-center justify-between">
          <div className="flex gap-1">
            {(['all', 'unread', 'high'] as const).map((filterType) => (
              <Button
                key={filterType}
                variant={filter === filterType ? "default" : "ghost"}
                size="sm"
                onClick={() => setFilter(filterType)}
                className="text-xs h-7"
              >
                {filterType === 'all' ? 'All' : 
                 filterType === 'unread' ? 'Unread' : 'High Priority'}
              </Button>
            ))}
          </div>
          <Filter className="w-4 h-4 text-muted-foreground" />
        </div>

        {/* Alerts List */}
        <ScrollArea className="h-80">
          <div className="space-y-3">
            {filteredAlerts.length === 0 ? (
              <div className="text-center py-8 space-y-2">
                <CheckCircle className="w-8 h-8 mx-auto text-green-500" />
                <p className="text-sm font-medium">All caught up!</p>
                <p className="text-xs text-muted-foreground">No new alerts to show</p>
              </div>
            ) : (
              filteredAlerts.map((alert, index) => (
                <motion.div
                  key={alert.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className={`glass-card p-3 space-y-2 ${
                    !alert.isRead ? 'ring-2 ring-blue-500/30' : ''
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-2 flex-1">
                      {getAlertIcon(alert.type)}
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center space-x-2 mb-1">
                          <h4 className="text-sm font-medium truncate">{alert.title}</h4>
                          <Badge variant="outline" className={getPriorityColor(alert.priority)}>
                            {alert.priority.toUpperCase()}
                          </Badge>
                        </div>
                        <p className="text-xs text-muted-foreground">{alert.description}</p>
                        
                        {alert.domain && (
                          <div className="text-xs font-medium text-blue-500 mt-1">
                            {alert.domain}
                          </div>
                        )}
                        
                        {alert.value && (
                          <div className="text-xs font-medium text-green-500 mt-1">
                            {formatCurrency(alert.value)}
                          </div>
                        )}
                      </div>
                    </div>
                    
                    <div className="flex items-center space-x-1">
                      {!alert.isRead && (
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => markAsRead(alert.id)}
                          className="h-6 w-6 p-0"
                        >
                          <CheckCircle className="w-3 h-3" />
                        </Button>
                      )}
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => dismissAlert(alert.id)}
                        className="h-6 w-6 p-0"
                      >
                        <X className="w-3 h-3" />
                      </Button>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-between pt-2 border-t border-white/10">
                    <div className="flex items-center space-x-1 text-xs text-muted-foreground">
                      <Clock className="w-3 h-3" />
                      <span>{formatTimestamp(alert.timestamp)}</span>
                    </div>
                    
                    {alert.action && (
                      <Button variant="outline" size="sm" className="text-xs h-6">
                        {alert.action}
                      </Button>
                    )}
                  </div>
                </motion.div>
              ))
            )}
          </div>
        </ScrollArea>

        {/* Quick Stats */}
        <div className="grid grid-cols-3 gap-3 pt-3 border-t border-white/10">
          <div className="text-center">
            <div className="text-sm font-bold text-red-500">
              {alertsData.alerts.filter(a => a.priority === 'high').length}
            </div>
            <div className="text-xs text-muted-foreground">High Priority</div>
          </div>
          <div className="text-center">
            <div className="text-sm font-bold text-yellow-500">
              {alertsData.alerts.filter(a => a.priority === 'medium').length}
            </div>
            <div className="text-xs text-muted-foreground">Medium</div>
          </div>
          <div className="text-center">
            <div className="text-sm font-bold text-green-500">
              {alertsData.alerts.filter(a => a.priority === 'low').length}
            </div>
            <div className="text-xs text-muted-foreground">Low Priority</div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
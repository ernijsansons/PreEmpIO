"use client"

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Brain, 
  Sparkles
} from 'lucide-react'

// Components
import { DashboardHeader } from '@/components/dashboard/header'
import { CrystalBallWidget } from '@/components/dashboard/crystal-ball-widget'
import { ViralCascadeWidget } from '@/components/dashboard/viral-cascade-widget'
import { VCIntelligenceWidget } from '@/components/dashboard/vc-intelligence-widget'
import { MarketOverviewWidget } from '@/components/dashboard/market-overview-widget'
import { TrendingDomainsWidget } from '@/components/dashboard/trending-domains-widget'
import { StatsOverview } from '@/components/dashboard/stats-overview'
import { AlertsPanel } from '@/components/dashboard/alerts-panel'
import { AIInsights } from '@/components/dashboard/ai-insights'

// Animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2
    }
  }
}

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: "easeOut"
    }
  }
}

export default function DashboardPage() {
  const [mounted, setMounted] = useState(false)
  const [selectedDomain, setSelectedDomain] = useState<string>('quantumai.com')
  
  const widgetRefs = React.useRef<(HTMLDivElement | null)[]>([])
  const totalWidgets = 6 // Crystal Ball, Market Overview, Alerts, Viral Cascade, VC Intelligence, Trending Domains

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'ArrowDown' || event.key === 'ArrowRight') {
      event.preventDefault()
      const currentIndex = widgetRefs.current.findIndex(ref => ref === document.activeElement)
      const nextIndex = currentIndex >= 0 ? (currentIndex + 1) % totalWidgets : 0
      widgetRefs.current[nextIndex]?.focus()
    } else if (event.key === 'ArrowUp' || event.key === 'ArrowLeft') {
      event.preventDefault()
      const currentIndex = widgetRefs.current.findIndex(ref => ref === document.activeElement)
      const prevIndex = currentIndex > 0 ? currentIndex - 1 : totalWidgets - 1
      widgetRefs.current[prevIndex]?.focus()
    }
  }

  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="crystal-orb w-24 h-24 animate-pulse-glow">
          <div className="w-full h-full flex items-center justify-center">
            <Brain className="w-8 h-8 text-white animate-pulse" />
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen" role="application" aria-label="Crystal Ball Dashboard">
      <DashboardHeader />
      
      <main className="container mx-auto px-6 py-8" role="main">
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="space-y-8"
          onKeyDown={handleKeyDown}
          tabIndex={-1}
        >
          {/* Welcome Section */}
          <motion.div variants={itemVariants} className="text-center space-y-4">
            <h1 className="text-4xl md:text-6xl font-bold gradient-text">
              🔮 Crystal Ball Dashboard
            </h1>
            <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
              Advanced AI-powered domain intelligence with quantum trend prediction, 
              viral cascade analysis, and venture capital movement tracking.
            </p>
          </motion.div>

          {/* Stats Overview */}
          <motion.div variants={itemVariants}>
            <StatsOverview />
          </motion.div>

          {/* Main Bento Grid Layout */}
          <motion.div 
            variants={itemVariants}
            className="bento-grid"
            role="region"
            aria-label="Dashboard widgets"
          >
            {/* Crystal Ball - Large Feature */}
            <motion.div 
              ref={(el) => (widgetRefs.current[0] = el)}
              className="bento-card-lg"
              whileHover={{ scale: 1.02 }}
              transition={{ duration: 0.2 }}
              role="article"
              aria-label="Crystal Ball predictions widget"
              tabIndex={0}
            >
              <CrystalBallWidget 
                domain={selectedDomain}
                onDomainChange={setSelectedDomain}
              />
            </motion.div>

            {/* Market Overview */}
            <motion.div 
              ref={(el) => (widgetRefs.current[1] = el)}
              className="bento-card-md"
              whileHover={{ scale: 1.02 }}
              transition={{ duration: 0.2 }}
              role="article"
              aria-label="Market overview widget"
              tabIndex={0}
            >
              <MarketOverviewWidget />
            </motion.div>

            {/* Alerts Panel */}
            <motion.div 
              ref={(el) => (widgetRefs.current[2] = el)}
              className="bento-card-sm"
              whileHover={{ scale: 1.02 }}
              transition={{ duration: 0.2 }}
              role="alert"
              aria-label="Alerts and notifications panel"
              tabIndex={0}
            >
              <AlertsPanel />
            </motion.div>

            {/* Viral Cascade */}
            <motion.div 
              ref={(el) => (widgetRefs.current[3] = el)}
              className="bento-card-md"
              whileHover={{ scale: 1.02 }}
              transition={{ duration: 0.2 }}
              role="article"
              aria-label="Viral cascade analysis widget"
              tabIndex={0}
            >
              <ViralCascadeWidget domain={selectedDomain} />
            </motion.div>

            {/* VC Intelligence */}
            <motion.div 
              ref={(el) => (widgetRefs.current[4] = el)}
              className="bento-card-md"
              whileHover={{ scale: 1.02 }}
              transition={{ duration: 0.2 }}
              role="article"
              aria-label="Venture capital intelligence widget"
              tabIndex={0}
            >
              <VCIntelligenceWidget sector="ai" />
            </motion.div>

            {/* Trending Domains */}
            <motion.div 
              ref={(el) => (widgetRefs.current[5] = el)}
              className="bento-card-md"
              whileHover={{ scale: 1.02 }}
              transition={{ duration: 0.2 }}
              role="article"
              aria-label="Trending domains widget"
              tabIndex={0}
            >
              <TrendingDomainsWidget onDomainSelect={setSelectedDomain} />
            </motion.div>

            {/* AI Insights - Full Width */}
            <motion.div 
              className="bento-card-feature"
              whileHover={{ scale: 1.01 }}
              transition={{ duration: 0.2 }}
              role="article"
              aria-label="AI insights and analysis widget"
              tabIndex={0}
            >
              <AIInsights domain={selectedDomain} />
            </motion.div>
          </motion.div>

          {/* Footer */}
          <motion.div 
            variants={itemVariants}
            className="text-center space-y-4 py-12"
            role="contentinfo"
            aria-label="Dashboard status information"
          >
            <div className="flex items-center justify-center space-x-2 text-sm text-muted-foreground">
              <Sparkles className="w-4 h-4" aria-hidden="true" />
              <span>Powered by Advanced AI • Real-time Intelligence • 2025 Technology</span>
              <Sparkles className="w-4 h-4" aria-hidden="true" />
            </div>
            
            <div className="flex items-center justify-center space-x-6 text-xs text-muted-foreground" role="status" aria-live="polite">
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" aria-hidden="true"></div>
                <span>Crystal Ball Active</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" aria-hidden="true"></div>
                <span>Neural Networks Online</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-purple-500 rounded-full animate-pulse" aria-hidden="true"></div>
                <span>Quantum Predictions Active</span>
              </div>
            </div>
          </motion.div>
        </motion.div>
      </main>
    </div>
  )
}
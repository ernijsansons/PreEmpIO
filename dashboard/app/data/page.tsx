"use client"

import { DataDashboard } from '@/components/dashboard/data-dashboard'
import { ErrorBoundary } from '@/components/ui/error-boundary'

export default function DataPage() {
  return (
    <ErrorBoundary>
      <DataDashboard />
    </ErrorBoundary>
  )
}

import type { Metadata } from 'next'
import { Inter, JetBrains_Mono } from 'next/font/google'
import './globals.css'
import { ThemeProvider } from '@/components/theme-provider'
import { Toaster } from '@/components/ui/toaster'
import { ErrorBoundary } from '@/components/ui/error-boundary'

const inter = Inter({ 
  subsets: ['latin'],
  variable: '--font-inter'
})

const jetbrainsMono = JetBrains_Mono({ 
  subsets: ['latin'],
  variable: '--font-mono'
})

export const metadata: Metadata = {
  title: 'Domain Radar Dashboard - AI-Powered Domain Intelligence',
  description: 'Advanced AI-powered dashboard for domain investment intelligence, trend prediction, and market analysis.',
  keywords: ['domain investing', 'AI predictions', 'market intelligence', 'venture capital', 'trend analysis'],
  authors: [{ name: 'Domain Radar Team' }],
  viewport: 'width=device-width, initial-scale=1',
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: 'white' },
    { media: '(prefers-color-scheme: dark)', color: 'black' },
  ],
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://domainradar.ai',
    siteName: 'Domain Radar Dashboard',
    title: 'Domain Radar - AI-Powered Domain Intelligence',
    description: 'Advanced AI-powered dashboard for domain investment intelligence, trend prediction, and market analysis.',
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: 'Domain Radar Dashboard',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Domain Radar - AI-Powered Domain Intelligence',
    description: 'Advanced AI-powered dashboard for domain investment intelligence, trend prediction, and market analysis.',
    images: ['/og-image.png'],
  },
  icons: {
    icon: '/favicon.ico',
    shortcut: '/favicon-16x16.png',
    apple: '/apple-touch-icon.png',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${inter.variable} ${jetbrainsMono.variable} font-sans antialiased min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 dark:from-slate-900 dark:via-slate-800 dark:to-indigo-900`}>
        <ThemeProvider
          attribute="class"
          defaultTheme="system"
          enableSystem
          disableTransitionOnChange
        >
          <div className="relative min-h-screen">
            {/* Background Effects */}
            <div className="fixed inset-0 overflow-hidden pointer-events-none">
              {/* Animated gradient orbs */}
              <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-crystal-gradient rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse"></div>
              <div className="absolute top-3/4 right-1/4 w-96 h-96 bg-neural-gradient rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse animation-delay-2000"></div>
              <div className="absolute bottom-1/4 left-1/2 w-96 h-96 bg-quantum-gradient rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-pulse animation-delay-4000"></div>
              
              {/* Grid pattern */}
              <div className="absolute inset-0 bg-[url('/grid.svg')] bg-center [mask-image:linear-gradient(180deg,white,rgba(255,255,255,0))] opacity-10"></div>
            </div>
            
            {/* Main content */}
            <div className="relative z-10">
              <ErrorBoundary>
                {children}
              </ErrorBoundary>
            </div>
          </div>
          
          <Toaster />
        </ThemeProvider>
      </body>
    </html>
  )
}
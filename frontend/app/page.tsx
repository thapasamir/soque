import Link from 'next/link'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ThemeSwitcher } from '@/components/theme-switcher'

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-amber-50 to-yellow-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 relative overflow-hidden">
      <ThemeSwitcher />
      {/* Background Elements */}
      <div className="absolute inset-0 bg-grid-slate-100 dark:bg-grid-slate-800 [mask-image:linear-gradient(0deg,white,rgba(255,255,255,0.6))] dark:[mask-image:linear-gradient(0deg,rgba(0,0,0,0.8),rgba(0,0,0,0.4))] -z-10"></div>
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-96 bg-gradient-to-b from-primary/5 to-transparent -z-10"></div>

      {/* Floating Elements */}
      <div className="absolute top-20 left-10 w-20 h-20 bg-gradient-to-br from-orange-500/20 to-red-500/20 dark:from-orange-400/30 dark:to-red-400/30 rounded-full blur-xl animate-float -z-10"></div>
      <div className="absolute top-40 right-20 w-32 h-32 bg-gradient-to-br from-amber-500/20 to-orange-500/20 dark:from-amber-400/30 dark:to-orange-400/30 rounded-full blur-2xl animate-float-delayed -z-10"></div>
      <div className="absolute bottom-40 left-1/4 w-24 h-24 bg-gradient-to-br from-yellow-500/20 to-orange-500/20 dark:from-yellow-400/30 dark:to-orange-400/30 rounded-full blur-xl animate-float -z-10"></div>
      <div className="absolute bottom-20 right-1/3 w-28 h-28 bg-gradient-to-br from-red-500/20 to-pink-500/20 dark:from-red-400/30 dark:pink-400/30 rounded-full blur-2xl animate-float-delayed -z-10"></div>

      {/* Hero Section */}
      <div className="container mx-auto px-4 py-24">
        <div className="text-center mb-24">
          {/* Badge */}
          <Badge variant="secondary" className="mb-6 px-6 py-3 text-sm font-medium bg-gradient-to-r from-orange-100 to-amber-100 dark:from-orange-900/50 dark:to-amber-900/50 text-orange-700 dark:text-orange-300 border-orange-200 dark:border-orange-700 shadow-lg backdrop-blur-sm">
            <span className="mr-2">🚀</span>
            Now with AI-powered content generation
          </Badge>

          <h1 className="text-7xl font-bold text-gray-900 dark:text-white mb-8 leading-tight">
            Your Social Media
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-500 via-red-500 to-pink-500 block animate-pulse">
              Autopilot
            </span>
          </h1>

          <p className="text-2xl text-gray-600 dark:text-gray-300 mb-12 max-w-4xl mx-auto leading-relaxed font-light">
            An AI-driven social media autopilot that creates, schedules, and posts multilingual content
            tailored to your brand and calendar - without the hassle of planning, writing, or designing.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-16">
            <Link href="/dashboard">
              <Button size="lg" className="bg-primary hover:bg-primary/90 text-lg px-10 py-6 rounded-full shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 animate-glow">
                Start Free Trial
                <span className="ml-2">→</span>
              </Button>
            </Link>
            <Link href="/calendar">
              <Button variant="outline" size="lg" className="text-lg px-10 py-6 rounded-full border-2 border-gray-300 text-gray-700 hover:bg-gray-100 hover:border-gray-400 hover:text-gray-900 transition-all duration-300 shadow-md hover:shadow-lg">
                <span className="mr-2">▶</span>
                View Demo
              </Button>
            </Link>
          </div>

          {/* Trust Indicators */}
          <div className="flex flex-wrap justify-center items-center gap-6 text-sm">
            <div className="flex items-center gap-3 bg-white/90 dark:bg-gray-800/90 backdrop-blur-sm px-6 py-3 rounded-full border border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="w-3 h-3 bg-gradient-to-r from-green-400 to-green-600 dark:from-green-300 dark:to-green-500 rounded-full animate-pulse"></div>
              <span className="font-semibold text-gray-700 dark:text-gray-300">No credit card required</span>
            </div>
            <div className="flex items-center gap-3 bg-white/90 dark:bg-gray-800/90 backdrop-blur-sm px-6 py-3 rounded-full border border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="w-3 h-3 bg-gradient-to-r from-green-400 to-green-600 dark:from-green-300 dark:to-green-500 rounded-full animate-pulse"></div>
              <span className="font-semibold text-gray-700 dark:text-gray-300">14-day free trial</span>
            </div>
            <div className="flex items-center gap-3 bg-white/90 dark:bg-gray-800/90 backdrop-blur-sm px-6 py-3 rounded-full border border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <div className="w-3 h-3 bg-gradient-to-r from-green-400 to-green-600 dark:from-green-300 dark:to-green-500 rounded-full animate-pulse"></div>
              <span className="font-semibold text-gray-700 dark:text-gray-300">Cancel anytime</span>
            </div>
          </div>
        </div>

        {/* Problem Statement */}
        <div className="max-w-6xl mx-auto mb-32">
          <div className="text-center mb-16">
            <Badge variant="outline" className="mb-6 px-8 py-4 text-base font-semibold bg-gradient-to-r from-orange-50 to-red-50 dark:from-orange-900/50 dark:to-red-900/50 backdrop-blur-sm border-orange-200 dark:border-orange-700 text-orange-700 dark:text-orange-300 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <span className="mr-3 text-lg">⚡</span>
              The Challenge
            </Badge>
            <h2 className="text-5xl font-bold text-gray-900 dark:text-white mb-8 leading-tight">
              Tired of Social Media
              <span className="text-red-500 dark:text-red-400 block mt-2">Chaos?</span>
            </h2>
            <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto leading-relaxed">
              Small organizations lack dedicated social media managers and waste time on manual tasks
            </p>
          </div>

          <div className="grid lg:grid-cols-2 gap-12">
            {/* Problem Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-red-50/40 to-red-100/60 dark:from-gray-900 dark:via-red-950/40 dark:to-red-900/60 backdrop-blur-xl shadow-xl hover:shadow-2xl dark:shadow-red-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-red-500/5 via-transparent to-red-600/10 dark:from-red-400/10 dark:to-red-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute top-0 right-0 w-40 h-40 bg-gradient-to-br from-red-400/20 to-red-600/20 dark:from-red-400/30 dark:to-red-500/30 rounded-full blur-3xl -translate-y-20 translate-x-20 group-hover:scale-125 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <CardTitle className="text-red-700 dark:text-red-300 flex items-center gap-4 text-3xl font-bold mb-4">
                  <div className="w-16 h-16 bg-gradient-to-br from-red-500 to-red-700 dark:from-red-400 dark:to-red-600 rounded-2xl flex items-center justify-center text-3xl shadow-lg shadow-red-500/25 dark:shadow-red-400/30 group-hover:scale-110 group-hover:rotate-6 transition-all duration-500">
                    😰
                  </div>
                  Current Pain Points
                </CardTitle>
              </CardHeader>
              <CardContent className="relative">
                <ul className="space-y-5">
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-red-100 dark:border-red-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-red-500 to-red-600 dark:from-red-400 dark:to-red-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">1</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Must manually track events, design posts, and adapt formats</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-red-100 dark:border-red-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-red-500 to-red-600 dark:from-red-400 dark:to-red-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">2</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Wasted time on repetitive content creation</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-red-100 dark:border-red-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-red-500 to-red-600 dark:from-red-400 dark:to-red-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">3</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Missing important dates = lost engagement</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-red-100 dark:border-red-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-red-500 to-red-600 dark:from-red-400 dark:to-red-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">4</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Bilingual content struggles</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-red-100 dark:border-red-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-red-500 to-red-600 dark:from-red-400 dark:to-red-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">5</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">High tool costs for small organizations</span>
                  </li>
                </ul>
              </CardContent>
            </Card>

            {/* Solution Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-green-50/40 to-green-100/60 dark:from-gray-900 dark:via-green-950/40 dark:to-green-900/60 backdrop-blur-xl shadow-xl hover:shadow-2xl dark:shadow-green-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:-rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-green-500/5 via-transparent to-green-600/10 dark:from-green-400/10 dark:to-green-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute top-0 left-0 w-40 h-40 bg-gradient-to-br from-green-400/20 to-green-600/20 dark:from-green-400/30 dark:to-green-500/30 rounded-full blur-3xl -translate-y-20 -translate-x-20 group-hover:scale-125 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <CardTitle className="text-green-700 dark:text-green-300 flex items-center gap-4 text-3xl font-bold mb-4">
                  <div className="w-16 h-16 bg-gradient-to-br from-green-500 to-green-700 dark:from-green-400 dark:to-green-600 rounded-2xl flex items-center justify-center text-3xl shadow-lg shadow-green-500/25 dark:shadow-green-400/30 group-hover:scale-110 group-hover:-rotate-6 transition-all duration-500">
                    ✨
                  </div>
                  Soque Solution
                </CardTitle>
              </CardHeader>
              <CardContent className="relative">
                <ul className="space-y-5">
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-green-100 dark:border-green-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-green-600 dark:from-green-400 dark:to-green-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">1</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Imports/provides Event Packs for holidays & awareness days</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-green-100 dark:border-green-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-green-600 dark:from-green-400 dark:to-green-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">2</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Auto-generates multilingual posts using your brand kit</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-green-100 dark:border-green-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-green-600 dark:from-green-400 dark:to-green-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">3</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Schedules & publishes automatically across platforms</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-green-100 dark:border-green-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-green-600 dark:from-green-400 dark:to-green-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">4</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Adapts to each platform&apos;s formats & requirements</span>
                  </li>
                  <li className="flex items-start gap-4 p-4 bg-white/70 dark:bg-gray-800/50 rounded-xl backdrop-blur-sm border border-green-100 dark:border-green-800/50 shadow-sm hover:shadow-md transition-all duration-300 group-hover:bg-white/80 dark:group-hover:bg-gray-800/70">
                    <div className="w-8 h-8 bg-gradient-to-br from-green-500 to-green-600 dark:from-green-400 dark:to-green-500 rounded-full flex items-center justify-center text-white text-sm font-bold flex-shrink-0 shadow-sm">5</div>
                    <span className="font-semibold text-gray-800 dark:text-gray-200 text-base leading-relaxed">Learns & recommends best posting times</span>
                  </li>
                </ul>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Key Features */}
        <div className="max-w-7xl mx-auto mb-32">
          <div className="text-center mb-20">
            <Badge variant="outline" className="mb-8 px-8 py-4 text-base font-semibold bg-gradient-to-r from-orange-50 to-amber-50 dark:from-orange-900/50 dark:to-amber-900/50 backdrop-blur-sm border-orange-200 dark:border-orange-700 text-orange-700 dark:text-orange-300 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
              <span className="mr-3 text-lg">✨</span>
              Features
            </Badge>
            <h2 className="text-5xl font-bold text-gray-900 dark:text-white mb-8 leading-tight">
              Everything You Need in
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-500 via-red-500 to-pink-500 dark:from-orange-400 dark:via-red-400 dark:to-pink-400 block mt-2">
                One Platform
              </span>
            </h2>
            <p className="text-xl text-gray-600 dark:text-gray-300 max-w-3xl mx-auto leading-relaxed">
              From event planning to content creation to analytics - all powered by AI
            </p>
          </div>

          <div className="grid lg:grid-cols-3 gap-8">
            {/* Smart Event Packs Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-blue-50/30 to-blue-100/40 dark:from-gray-900 dark:via-blue-950/30 dark:to-blue-900/40 backdrop-blur-xl shadow-lg hover:shadow-2xl dark:shadow-blue-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-blue-500/5 via-transparent to-blue-600/10 dark:from-blue-400/10 dark:to-blue-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-blue-400/20 to-blue-600/20 dark:from-blue-400/30 dark:to-blue-500/30 rounded-full blur-2xl -translate-y-16 translate-x-16 group-hover:scale-150 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <div className="relative">
                  <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-blue-700 dark:from-blue-400 dark:to-blue-600 rounded-3xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 group-hover:rotate-6 transition-all duration-500 shadow-lg shadow-blue-500/25 dark:shadow-blue-400/30">
                    📅
                  </div>
                  <div className="absolute -top-1 -right-1 w-6 h-6 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300 delay-200 animate-pulse"></div>
                </div>
                <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-blue-700 dark:group-hover:text-blue-300 transition-colors duration-300">
                  Smart Event Packs
                </CardTitle>
                <CardDescription className="text-gray-600 dark:text-gray-300 font-semibold text-lg leading-relaxed">
                  Pre-loaded festivals, holidays, and awareness days
                </CardDescription>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-gray-700 dark:text-gray-300 mb-6 leading-relaxed text-base">
                  Pre-loaded with major holidays, awareness days, and org-specific events.
                  Import your calendar for custom events and never miss important dates.
                </p>
                <div className="inline-flex items-center gap-3 px-4 py-2 bg-gradient-to-r from-blue-50 to-blue-100 dark:from-blue-900/50 dark:to-blue-800/50 border border-blue-200 dark:border-blue-700 text-blue-800 dark:text-blue-200 rounded-full text-sm font-semibold shadow-sm hover:shadow-md transition-shadow duration-300">
                  <div className="w-3 h-3 bg-gradient-to-r from-blue-500 to-blue-600 dark:from-blue-400 dark:to-blue-500 rounded-full animate-pulse"></div>
                  Triggers posts at T-7, T-3, T-1, T+0
                </div>
              </CardContent>
            </Card>

            {/* Brand Kit Integration Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-purple-50/30 to-purple-100/40 dark:from-gray-900 dark:via-purple-950/30 dark:to-purple-900/40 backdrop-blur-xl shadow-lg hover:shadow-2xl dark:shadow-purple-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:-rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-purple-500/5 via-transparent to-purple-600/10 dark:from-purple-400/10 dark:to-purple-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute top-0 left-0 w-32 h-32 bg-gradient-to-br from-purple-400/20 to-purple-600/20 dark:from-purple-400/30 dark:to-purple-500/30 rounded-full blur-2xl -translate-y-16 -translate-x-16 group-hover:scale-150 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <div className="relative">
                  <div className="w-20 h-20 bg-gradient-to-br from-purple-500 to-purple-700 dark:from-purple-400 dark:to-purple-600 rounded-3xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 group-hover:-rotate-6 transition-all duration-500 shadow-lg shadow-purple-500/25 dark:shadow-purple-400/30">
                    🎨
                  </div>
                  <div className="absolute -top-1 -left-1 w-6 h-6 bg-gradient-to-br from-pink-400 to-purple-500 rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300 delay-200 animate-pulse"></div>
                </div>
                <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-purple-700 dark:group-hover:text-purple-300 transition-colors duration-300">
                  Brand Kit Integration
                </CardTitle>
                <CardDescription className="text-gray-600 dark:text-gray-300 font-semibold text-lg leading-relaxed">
                  Your brand, your voice, automatically applied
                </CardDescription>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-gray-700 dark:text-gray-300 mb-6 leading-relaxed text-base">
                  Upload your logo, set brand colors and fonts, define tone of voice, and create banned words list.
                  All content automatically follows your brand guidelines.
                </p>
                <div className="inline-flex items-center gap-3 px-4 py-2 bg-gradient-to-r from-purple-50 to-purple-100 dark:from-purple-900/50 dark:to-purple-800/50 border border-purple-200 dark:border-purple-700 text-purple-800 dark:text-purple-200 rounded-full text-sm font-semibold shadow-sm hover:shadow-md transition-shadow duration-300">
                  <div className="w-3 h-3 bg-gradient-to-r from-purple-500 to-purple-600 dark:from-purple-400 dark:to-purple-500 rounded-full animate-pulse"></div>
                  Professional templates with your branding
                </div>
              </CardContent>
            </Card>

            {/* AI Content Generation Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-green-50/30 to-green-100/40 dark:from-gray-900 dark:via-green-950/30 dark:to-green-900/40 backdrop-blur-xl shadow-lg hover:shadow-2xl dark:shadow-green-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-green-500/5 via-transparent to-green-600/10 dark:from-green-400/10 dark:to-green-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute bottom-0 right-0 w-32 h-32 bg-gradient-to-br from-green-400/20 to-green-600/20 dark:from-green-400/30 dark:to-green-500/30 rounded-full blur-2xl translate-y-16 translate-x-16 group-hover:scale-150 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <div className="relative">
                  <div className="w-20 h-20 bg-gradient-to-br from-green-500 to-green-700 dark:from-green-400 dark:to-green-600 rounded-3xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 group-hover:rotate-6 transition-all duration-500 shadow-lg shadow-green-500/25 dark:shadow-green-400/30">
                    🤖
                  </div>
                  <div className="absolute -bottom-1 -right-1 w-6 h-6 bg-gradient-to-br from-emerald-400 to-green-500 rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300 delay-200 animate-pulse"></div>
                </div>
                <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-green-700 dark:group-hover:text-green-300 transition-colors duration-300">
                  AI Content Generation
                </CardTitle>
                <CardDescription className="text-gray-600 dark:text-gray-300 font-semibold text-lg leading-relaxed">
                  Multilingual captions and images, auto-generated
                </CardDescription>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-gray-700 dark:text-gray-300 mb-6 leading-relaxed text-base">
                  AI generates multilingual captions with hashtags and emojis using your brand voice.
                  Creates professional images with your brand elements and templates.
                </p>
                <div className="inline-flex items-center gap-3 px-4 py-2 bg-gradient-to-r from-green-50 to-green-100 dark:from-green-900/50 dark:to-green-800/50 border border-green-200 dark:border-green-700 text-green-800 dark:text-green-200 rounded-full text-sm font-semibold shadow-sm hover:shadow-md transition-shadow duration-300">
                  <div className="w-3 h-3 bg-gradient-to-r from-green-500 to-green-600 dark:from-green-400 dark:to-green-500 rounded-full animate-pulse"></div>
                  Optimized for each platform&apos;s requirements
                </div>
              </CardContent>
            </Card>

            {/* Multi-Platform Posting Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-orange-50/30 to-orange-100/40 dark:from-gray-900 dark:via-orange-950/30 dark:to-orange-900/40 backdrop-blur-xl shadow-lg hover:shadow-2xl dark:shadow-orange-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:-rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-orange-500/5 via-transparent to-orange-600/10 dark:from-orange-400/10 dark:to-orange-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-orange-400/20 to-red-500/20 dark:from-orange-400/30 dark:to-red-500/30 rounded-full blur-2xl -translate-y-16 translate-x-16 group-hover:scale-150 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <div className="relative">
                  <div className="w-20 h-20 bg-gradient-to-br from-orange-500 to-red-600 dark:from-orange-400 dark:to-red-500 rounded-3xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 group-hover:-rotate-6 transition-all duration-500 shadow-lg shadow-orange-500/25 dark:shadow-orange-400/30">
                    📱
                  </div>
                  <div className="absolute -top-1 -left-1 w-6 h-6 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300 delay-200 animate-pulse"></div>
                </div>
                <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-orange-700 dark:group-hover:text-orange-300 transition-colors duration-300">
                  Multi-Platform Posting
                </CardTitle>
                <CardDescription className="text-gray-600 dark:text-gray-300 font-semibold text-lg leading-relaxed">
                  Facebook, Instagram, LinkedIn, Twitter - all covered
                </CardDescription>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-gray-700 dark:text-gray-300 mb-6 leading-relaxed text-base">
                  Schedule and publish to multiple platforms with automatic format adaptation.
                  Queue management with retries and audit logs.
                </p>
                <div className="inline-flex items-center gap-3 px-4 py-2 bg-gradient-to-r from-orange-50 to-orange-100 dark:from-orange-900/50 dark:to-orange-800/50 border border-orange-200 dark:border-orange-700 text-orange-800 dark:text-orange-200 rounded-full text-sm font-semibold shadow-sm hover:shadow-md transition-shadow duration-300">
                  <div className="w-3 h-3 bg-gradient-to-r from-orange-500 to-red-500 dark:from-orange-400 dark:to-red-400 rounded-full animate-pulse"></div>
                  Drag-and-drop calendar interface
                </div>
              </CardContent>
            </Card>

            {/* Smart Analytics Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-indigo-50/30 to-indigo-100/40 dark:from-gray-900 dark:via-indigo-950/30 dark:to-indigo-900/40 backdrop-blur-xl shadow-lg hover:shadow-2xl dark:shadow-indigo-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 via-transparent to-indigo-600/10 dark:from-indigo-400/10 dark:to-indigo-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute bottom-0 left-0 w-32 h-32 bg-gradient-to-br from-indigo-400/20 to-blue-600/20 dark:from-indigo-400/30 dark:to-blue-500/30 rounded-full blur-2xl translate-y-16 -translate-x-16 group-hover:scale-150 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <div className="relative">
                  <div className="w-20 h-20 bg-gradient-to-br from-indigo-500 to-blue-700 dark:from-indigo-400 dark:to-blue-600 rounded-3xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 group-hover:rotate-6 transition-all duration-500 shadow-lg shadow-indigo-500/25 dark:shadow-indigo-400/30">
                    📊
                  </div>
                  <div className="absolute -bottom-1 -left-1 w-6 h-6 bg-gradient-to-br from-cyan-400 to-indigo-500 rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300 delay-200 animate-pulse"></div>
                </div>
                <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-indigo-700 dark:group-hover:text-indigo-300 transition-colors duration-300">
                  Smart Analytics
                </CardTitle>
                <CardDescription className="text-gray-600 dark:text-gray-300 font-semibold text-lg leading-relaxed">
                  Performance insights and optimization tips
                </CardDescription>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-gray-700 dark:text-gray-300 mb-6 leading-relaxed text-base">
                  Track post performance with engagement metrics and learn optimal posting patterns.
                  Get insights on best posting times and cadence for your audience.
                </p>
                <div className="inline-flex items-center gap-3 px-4 py-2 bg-gradient-to-r from-indigo-50 to-indigo-100 dark:from-indigo-900/50 dark:to-indigo-800/50 border border-indigo-200 dark:border-indigo-700 text-indigo-800 dark:text-indigo-200 rounded-full text-sm font-semibold shadow-sm hover:shadow-md transition-shadow duration-300">
                  <div className="w-3 h-3 bg-gradient-to-r from-indigo-500 to-blue-600 dark:from-indigo-400 dark:to-blue-500 rounded-full animate-pulse"></div>
                  CSV/PDF export for client reporting
                </div>
              </CardContent>
            </Card>

            {/* Perfect for Small Orgs Card */}
            <Card className="group relative overflow-hidden border-0 bg-gradient-to-br from-white via-pink-50/30 to-pink-100/40 dark:from-gray-900 dark:via-pink-950/30 dark:to-pink-900/40 backdrop-blur-xl shadow-lg hover:shadow-2xl dark:shadow-pink-500/10 transition-all duration-700 transform hover:-translate-y-3 hover:-rotate-1">
              <div className="absolute inset-0 bg-gradient-to-br from-pink-500/5 via-transparent to-rose-600/10 dark:from-pink-400/10 dark:to-rose-500/15 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
              <div className="absolute top-0 left-0 w-32 h-32 bg-gradient-to-br from-pink-400/20 to-rose-600/20 dark:from-pink-400/30 dark:to-rose-500/30 rounded-full blur-2xl -translate-y-16 -translate-x-16 group-hover:scale-150 transition-transform duration-700"></div>

              <CardHeader className="relative pb-6 pt-8">
                <div className="relative">
                  <div className="w-20 h-20 bg-gradient-to-br from-pink-500 to-rose-700 dark:from-pink-400 dark:to-rose-600 rounded-3xl flex items-center justify-center text-3xl mb-6 group-hover:scale-110 group-hover:-rotate-6 transition-all duration-500 shadow-lg shadow-pink-500/25 dark:shadow-pink-400/30">
                    🎯
                  </div>
                  <div className="absolute -top-1 -right-1 w-6 h-6 bg-gradient-to-br from-rose-400 to-pink-500 rounded-full opacity-0 group-hover:opacity-100 transition-all duration-300 delay-200 animate-pulse"></div>
                </div>
                <CardTitle className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-pink-700 dark:group-hover:text-pink-300 transition-colors duration-300">
                  Perfect for Small Orgs
                </CardTitle>
                <CardDescription className="text-gray-600 dark:text-gray-300 font-semibold text-lg leading-relaxed">
                  Schools, NGOs, clinics, restaurants, and more
                </CardDescription>
              </CardHeader>
              <CardContent className="relative">
                <p className="text-gray-700 dark:text-gray-300 mb-6 leading-relaxed text-base">
                  Perfect for small orgs/NGOs (schools, clinics, clubs, churches, shops),
                  SMBs (restaurants, gyms, salons, tuition centers), and agencies managing multiple clients.
                </p>
                <div className="inline-flex items-center gap-3 px-4 py-2 bg-gradient-to-r from-pink-50 to-rose-100 dark:from-pink-900/50 dark:to-rose-800/50 border border-pink-200 dark:border-pink-700 text-pink-800 dark:text-pink-200 rounded-full text-sm font-semibold shadow-sm hover:shadow-md transition-shadow duration-300">
                  <div className="w-3 h-3 bg-gradient-to-r from-pink-500 to-rose-600 dark:from-pink-400 dark:to-rose-500 rounded-full animate-pulse"></div>
                  Affordable pricing, no complex features
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* CTA Section */}
        <div className="max-w-5xl mx-auto text-center mb-20">
          <div className="relative group">
            {/* Background Elements */}
            <div className="absolute inset-0 bg-gradient-to-r from-orange-500/10 via-red-500/10 to-pink-500/10 dark:from-orange-400/20 dark:via-red-400/20 dark:to-pink-400/20 rounded-3xl blur-3xl group-hover:scale-105 transition-transform duration-700"></div>
            <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-full bg-gradient-to-b from-primary/5 to-transparent dark:from-primary/10 rounded-3xl"></div>

            <Card className="relative bg-white/90 dark:bg-gray-900/90 backdrop-blur-xl border-0 shadow-2xl dark:shadow-orange-500/10 overflow-hidden group-hover:shadow-3xl transition-all duration-700">
              <div className="absolute inset-0 bg-gradient-to-br from-orange-500/5 via-transparent to-red-500/5 dark:from-orange-400/10 dark:via-transparent dark:to-red-400/10 group-hover:opacity-80 transition-opacity duration-500"></div>

              {/* Floating Elements */}
              <div className="absolute top-10 right-10 w-20 h-20 bg-gradient-to-br from-orange-400/20 to-red-500/20 dark:from-orange-400/30 dark:to-red-500/30 rounded-full blur-2xl group-hover:scale-125 transition-transform duration-700"></div>
              <div className="absolute bottom-10 left-10 w-16 h-16 bg-gradient-to-br from-pink-400/20 to-orange-500/20 dark:from-pink-400/30 dark:to-orange-500/30 rounded-full blur-xl group-hover:scale-110 transition-transform duration-700"></div>

              <CardContent className="relative py-20 px-8">
                <Badge variant="secondary" className="mb-8 px-8 py-4 text-base font-semibold bg-gradient-to-r from-orange-100 to-amber-100 dark:from-orange-900/70 dark:to-amber-900/70 text-orange-700 dark:text-orange-300 border-orange-200 dark:border-orange-700 shadow-lg backdrop-blur-sm hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1">
                  <span className="mr-3 text-lg">🎯</span>
                  Ready to get started?
                </Badge>

                <h2 className="text-6xl font-bold text-gray-900 dark:text-white mb-8 leading-tight">
                  Ready to Transform Your
                  <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-500 via-red-500 to-pink-500 dark:from-orange-400 dark:via-red-400 dark:to-pink-400 block mt-2 group-hover:animate-pulse">
                    Social Media?
                  </span>
                </h2>

                <p className="text-2xl text-gray-600 dark:text-gray-300 mb-16 max-w-4xl mx-auto leading-relaxed font-light">
                  Help your small organization consistently create professional social content without the hassle.
                </p>

                <div className="flex flex-col sm:flex-row gap-8 justify-center mb-12">
                  <Link href="/dashboard">
                    <Button size="lg" className="bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-600 hover:to-red-600 dark:from-orange-400 dark:to-red-400 dark:hover:from-orange-500 dark:hover:to-red-500 text-white text-xl px-16 py-8 rounded-full shadow-xl hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 hover:scale-105 group-hover:animate-bounce">
                      Start Your Free Trial
                      <span className="ml-3 text-2xl">→</span>
                    </Button>
                  </Link>
                  <Link href="/calendar">
                    <Button variant="outline" size="lg" className="text-xl px-16 py-8 rounded-full border-2 border-gray-300 dark:border-gray-600 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800 hover:border-gray-400 dark:hover:border-gray-500 hover:text-gray-900 dark:hover:text-white transition-all duration-300 shadow-lg hover:shadow-xl transform hover:-translate-y-1">
                      <span className="mr-3 text-xl">▶</span>
                      Schedule a Demo
                    </Button>
                  </Link>
                </div>

                <div className="flex flex-wrap justify-center items-center gap-8 text-base">
                  <div className="flex items-center gap-4 bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm px-8 py-4 rounded-full border border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 group-hover:scale-105">
                    <div className="w-4 h-4 bg-gradient-to-r from-green-400 to-green-600 dark:from-green-300 dark:to-green-500 rounded-full animate-pulse"></div>
                    <span className="font-semibold text-gray-700 dark:text-gray-300">No credit card required</span>
                  </div>
                  <div className="flex items-center gap-4 bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm px-8 py-4 rounded-full border border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 group-hover:scale-105">
                    <div className="w-4 h-4 bg-gradient-to-r from-green-400 to-green-600 dark:from-green-300 dark:to-green-500 rounded-full animate-pulse"></div>
                    <span className="font-semibold text-gray-700 dark:text-gray-300">14-day free trial</span>
                  </div>
                  <div className="flex items-center gap-4 bg-white/80 dark:bg-gray-800/80 backdrop-blur-sm px-8 py-4 rounded-full border border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 group-hover:scale-105">
                    <div className="w-4 h-4 bg-gradient-to-r from-green-400 to-green-600 dark:from-green-300 dark:to-green-500 rounded-full animate-pulse"></div>
                    <span className="font-semibold text-gray-700 dark:text-gray-300">Cancel anytime</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}

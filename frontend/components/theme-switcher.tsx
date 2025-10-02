'use client'

import { useState, useEffect } from 'react'
import { Button } from '@/components/ui/button'

export function ThemeSwitcher() {
  const [isDarkMode, setIsDarkMode] = useState(false)

  useEffect(() => {
    // Apply dark/light theme
    const root = document.documentElement
    
    if (isDarkMode) {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
  }, [isDarkMode])

  const toggleTheme = () => {
    setIsDarkMode(!isDarkMode)
  }

  return (
    <div className="fixed top-6 right-6 z-50">
      <Button
        onClick={toggleTheme}
        variant="outline"
        size="sm"
        className="bg-white/90 dark:bg-gray-800/90 backdrop-blur-sm border-gray-200 dark:border-gray-700 shadow-lg hover:shadow-xl transition-all duration-300 group"
      >
        <div className="flex items-center gap-2">
          <div className="relative w-6 h-6">
            {/* Light Mode Icon */}
            <div className={`absolute inset-0 transition-all duration-500 ${!isDarkMode ? 'opacity-100 scale-100 rotate-0' : 'opacity-0 scale-75 rotate-180'}`}>
              <div className="w-4 h-4 bg-gradient-to-r from-yellow-400 to-orange-500 rounded-full flex items-center justify-center">
                <span className="text-xs">☀️</span>
              </div>
            </div>
            {/* Dark Mode Icon */}
            <div className={`absolute inset-0 transition-all duration-500 ${isDarkMode ? 'opacity-100 scale-100 rotate-0' : 'opacity-0 scale-75 -rotate-180'}`}>
              <div className="w-4 h-4 bg-gradient-to-r from-slate-600 to-slate-800 rounded-full flex items-center justify-center">
                <span className="text-xs">🌙</span>
              </div>
            </div>
          </div>
          <span className="text-sm font-medium transition-colors duration-300 text-gray-700 dark:text-gray-300">
            {isDarkMode ? 'Dark' : 'Light'}
          </span>
        </div>
      </Button>
    </div>
  )
}


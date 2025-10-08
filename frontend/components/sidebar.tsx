'use client';

import { useState } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { useAuth } from '@/providers/auth-provider';
import { cn } from '@/lib/utils';
import { 
  Home, 
  Calendar, 
  Link, 
  Bot, 
  BarChart3, 
  Clock, 
  Settings, 
  ChevronLeft, 
  ChevronRight, 
  Menu,
  LogOut,
  Target,
  Users,
  FileText,
  Zap,
  Inbox,
  HelpCircle,
  PenTool,
  Building2
} from 'lucide-react';

const navigationItems = [
  {
    name: 'Dashboard',
    href: '/dashboard',
    icon: Home,
    description: 'Overview & quick actions'
  },
  {
    name: 'Calendar',
    href: '/calendar',
    icon: Calendar,
    description: 'Cultural events & holidays'
  },
  {
    name: 'Social Accounts',
    href: '/social-accounts',
    icon: Link,
    description: 'Manage connections'
  },
  {
    name: 'Posts',
    href: '/posts',
    icon: PenTool,
    description: 'Create & manage posts'
  },
  {
    name: 'Users and Roles',
    href: '/user_and_roles',
    icon: Users,
    description: 'Manage users, roles & permissions'
  },
  {
    name: 'AI Content',
    href: '/ai-content',
    icon: Bot,
    description: 'Generate posts',
    comingSoon: true
  },
  {
    name: 'Analytics',
    href: '/analytics',
    icon: BarChart3,
    description: 'Performance metrics',
    comingSoon: true
  },
  {
    name: 'Scheduler',
    href: '/scheduler',
    icon: Clock,
    description: 'Schedule posts',
    comingSoon: true
  },
  {
    name: 'Settings',
    href: '/settings',
    icon: Settings,
    description: 'Configure preferences'
  },
  // Future navigation items to demonstrate scrolling
  {
    name: 'Team',
    href: '/team',
    icon: Users,
    description: 'Manage team members',
    comingSoon: true
  },
  {
    name: 'Templates',
    href: '/templates',
    icon: FileText,
    description: 'Content templates',
    comingSoon: true
  },
  {
    name: 'Automation',
    href: '/automation',
    icon: Zap,
    description: 'Workflow automation',
    comingSoon: true
  },
  {
    name: 'Inbox',
    href: '/inbox',
    icon: Inbox,
    description: 'Messages & notifications',
    comingSoon: true
  },
  {
    name: 'Help & Support',
    href: '/help',
    icon: HelpCircle,
    description: 'Get help and support',
    comingSoon: true
  }
];

interface SidebarProps {
  isOpen: boolean;
  setIsOpen: (open: boolean) => void;
}

export function Sidebar({ isOpen, setIsOpen }: SidebarProps) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, logout } = useAuth();

  const handleNavigation = (href: string, comingSoon?: boolean) => {
    if (!comingSoon) {
      router.push(href);
      // Close sidebar on mobile after navigation
      if (window.innerWidth < 768) {
        setIsOpen(false);
      }
    }
  };

  return (
    <>
      {/* Mobile Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 backdrop-blur-sm z-40 lg:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Sidebar */}
      <div
        className={cn(
          "fixed left-0 top-0 h-screen bg-white/95 dark:bg-gray-900/95 backdrop-blur-xl border-r border-gray-200 dark:border-gray-700 z-50 transition-all duration-300 ease-in-out",
          isOpen ? "w-64" : "w-16",
          "lg:static lg:translate-x-0 lg:flex-shrink-0",
          !isOpen && "lg:w-16",
          isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        )}
      >
        <div className="flex flex-col h-full">
          {/* Header - Fixed */}
          <div className="flex-shrink-0 p-4 border-b border-gray-200 dark:border-gray-700">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-orange-500 to-red-500 rounded-xl flex items-center justify-center text-white shadow-lg shrink-0">
                <Target size={20} />
              </div>
              {isOpen && (
                <div className="min-w-0 flex-1">
                  <h1 className="text-lg font-bold text-gray-900 dark:text-white truncate">
                    Soque
                  </h1>
                  <p className="text-xs text-gray-600 dark:text-gray-400 truncate">
                    Social Media Automation
                  </p>
                </div>
              )}
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setIsOpen(!isOpen)}
                className="shrink-0 lg:flex hidden"
              >
                {isOpen ? <ChevronLeft size={16} /> : <ChevronRight size={16} />}
              </Button>
            </div>
          </div>

          {/* Navigation - Scrollable */}
          <nav className="flex-1 min-h-0 overflow-y-auto scrollbar-thin smooth-scroll">
            <div className="p-3">
              <div className="space-y-1">
              {navigationItems.map((item) => {
                const isActive = pathname === item.href || (item.href === '/user_and_roles' && pathname.startsWith('/user_and_roles'));
                return (
                  <button
                    key={item.name}
                    onClick={() => handleNavigation(item.href, item.comingSoon)}
                    className={cn(
                      "w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-left transition-all duration-200 group relative",
                      isActive
                        ? "bg-orange-500 text-white shadow-md"
                        : item.comingSoon
                        ? "text-gray-400 dark:text-gray-600 cursor-not-allowed"
                        : "text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-800",
                      !isOpen && "justify-center px-2"
                    )}
                    disabled={item.comingSoon}
                    title={!isOpen ? item.name : item.description}
                  >
                    <item.icon 
                      size={isOpen ? 18 : 20} 
                      className="shrink-0" 
                    />
                    {isOpen && (
                      <>
                        <div className="min-w-0 flex-1">
                          <span className="font-medium text-sm block truncate">
                            {item.name}
                          </span>
                          <span className="text-xs opacity-75 truncate block">
                            {item.description}
                          </span>
                        </div>
                        {item.comingSoon && (
                          <Badge variant="secondary" className="text-xs shrink-0">
                            Soon
                          </Badge>
                        )}
                      </>
                    )}
                    {!isOpen && item.comingSoon && (
                      <div className="absolute -top-1 -right-1 w-2 h-2 bg-gray-400 rounded-full"></div>
                    )}
                  </button>
                );
              })}
              </div>
            </div>
          </nav>

          {/* User Section - Fixed at Bottom */}
          <div className="flex-shrink-0 p-3 border-t border-gray-200 dark:border-gray-700">
            {isOpen ? (
              <div className="space-y-3">
                <div className="flex items-center gap-3 p-3 bg-gray-50 dark:bg-gray-800 rounded-lg">
                  <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-white font-semibold shrink-0">
                    {user?.first_name?.[0]?.toUpperCase()}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
                      {user?.first_name} {user?.last_name}
                    </p>
                    <p className="text-xs text-gray-600 dark:text-gray-400 truncate">
                      {user?.email}
                    </p>
                  </div>
                  <Badge variant="secondary" className="text-xs shrink-0">
                    {user?.is_verified ? '✓' : '⚠'}
                  </Badge>
                </div>
                <Button
                  onClick={logout}
                  variant="outline"
                  size="sm"
                  className="w-full justify-start gap-2"
                >
                  <LogOut size={16} />
                  Sign out
                </Button>
              </div>
            ) : (
              <div className="space-y-2">
                <button
                  className="w-full p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
                  title={`${user?.first_name} ${user?.last_name}`}
                >
                  <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-white font-semibold text-sm mx-auto">
                    {user?.first_name?.[0]?.toUpperCase()}
                  </div>
                </button>
                <Button
                  onClick={logout}
                  variant="ghost"
                  size="sm"
                  className="w-full p-2 justify-center"
                  title="Sign out"
                >
                  <LogOut size={16} />
                </Button>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}

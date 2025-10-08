'use client';

import { useAuth } from '@/providers/auth-provider';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useProtectedRoute } from '@/hooks/use-protected-route';
import { useRouter } from 'next/navigation';
import { useState, useEffect, useMemo } from 'react';
import { 
  Calendar, 
  Link, 
  Bot, 
  BarChart3, 
  Clock, 
  Settings,
  PenTool,
  TrendingUp,
  FileText,
  CheckCircle2,
  XCircle,
  Calendar as CalendarIcon,
  Facebook,
  Instagram,
  Share2,
} from 'lucide-react';
import { useGetPostStats } from '@/services';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { format, subDays, startOfDay, endOfDay } from 'date-fns';

const COLORS = {
  published: '#10b981', // green
  scheduled: '#3b82f6', // blue
  draft: '#6b7280', // gray
  failed: '#ef4444', // red
  total: '#8b5cf6', // purple
};

const CHART_COLORS = ['#10b981', '#3b82f6', '#6b7280', '#ef4444', '#8b5cf6'];

export default function DashboardPage() {
  // Protect this route
  const { isLoading } = useProtectedRoute();
  const { user, logout } = useAuth();
  const router = useRouter();
  const [currentTime, setCurrentTime] = useState(new Date());
  const [dateRange, setDateRange] = useState<number>(30); // Default to 30 days
  const [selectedPlatform, setSelectedPlatform] = useState<string>('all'); // Default to all platforms
  
  // Get post statistics with date and platform filtering
  const { data: postStats, isLoading: statsLoading } = useGetPostStats(dateRange, undefined, undefined, selectedPlatform);

  // Update time every minute
  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(new Date()), 60000);
    return () => clearInterval(timer);
  }, []);

  // Prepare chart data
  const chartData = useMemo(() => {
    if (!postStats?.daily_stats || postStats.daily_stats.length === 0) {
      // Generate empty data for the selected range if no data
      const emptyData = [];
      const today = new Date();
      for (let i = dateRange - 1; i >= 0; i--) {
        const date = subDays(today, i);
        emptyData.push({
          date: format(date, 'MMM dd'),
          fullDate: format(date, 'yyyy-MM-dd'),
          total: 0,
          published: 0,
          scheduled: 0,
          draft: 0,
          failed: 0,
        });
      }
      return emptyData;
    }

    return postStats.daily_stats.map((stat) => ({
      date: format(new Date(stat.date), 'MMM dd'),
      fullDate: stat.date,
      total: stat.total,
      published: stat.published,
      scheduled: stat.scheduled,
      draft: stat.draft,
      failed: stat.failed,
    }));
  }, [postStats?.daily_stats, dateRange]);

  // Prepare pie chart data
  const pieChartData = useMemo(() => {
    if (!postStats) return [];
    
    return [
      { name: 'Published', value: postStats.published_posts, color: COLORS.published },
      { name: 'Scheduled', value: postStats.scheduled_posts, color: COLORS.scheduled },
      { name: 'Drafts', value: postStats.draft_posts, color: COLORS.draft },
      { name: 'Failed', value: postStats.failed_posts, color: COLORS.failed },
    ].filter(item => item.value > 0);
  }, [postStats]);

  const features = [
    {
      id: 'calendar',
      icon: Calendar,
      title: 'Event Calendar',
      description: 'View upcoming cultural events and holidays',
      color: 'from-blue-500 to-blue-600',
      hoverColor: 'from-blue-600 to-blue-700',
      route: '/calendar',
      status: 'available'
    },
    {
      id: 'ai-content',
      icon: Bot,
      title: 'AI Content',
      description: 'Generate multilingual social media posts',
      color: 'from-green-500 to-green-600',
      hoverColor: 'from-green-600 to-green-700',
      route: '/ai-content',
      status: 'coming-soon'
    },
    {
      id: 'social-accounts',
      icon: Link,
      title: 'Social Accounts',
      description: 'Connect and manage your social media platforms',
      color: 'from-orange-500 to-red-500',
      hoverColor: 'from-orange-600 to-red-600',
      route: '/social-accounts',
      status: 'available'
    },
    {
      id: 'posts',
      icon: PenTool,
      title: 'Posts',
      description: 'Create and manage your social media posts',
      color: 'from-purple-500 to-purple-600',
      hoverColor: 'from-purple-600 to-purple-700',
      route: '/posts',
      status: 'available'
    },
    {
      id: 'analytics',
      icon: BarChart3,
      title: 'Analytics',
      description: 'Track your social media performance',
      color: 'from-pink-500 to-rose-500',
      hoverColor: 'from-pink-600 to-rose-600',
      route: '/analytics',
      status: 'coming-soon'
    },
    {
      id: 'scheduler',
      icon: Clock,
      title: 'Post Scheduler',
      description: 'Schedule your posts across platforms',
      color: 'from-indigo-500 to-indigo-600',
      hoverColor: 'from-indigo-600 to-indigo-700',
      route: '/scheduler',
      status: 'coming-soon'
    },
    {
      id: 'settings',
      icon: Settings,
      title: 'Settings',
      description: 'Configure your brand kit and preferences',
      color: 'from-purple-500 to-purple-600',
      hoverColor: 'from-purple-600 to-purple-700',
      route: '/settings',
      status: 'available'
    }
  ];

  const handleFeatureClick = (feature: any) => {
    if (feature.status === 'available') {
      router.push(feature.route);
    }
  };

  // Show loading while checking auth
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    );
  }

  return (
    <div className="p-6 lg:p-8 max-w-7xl mx-auto">
      {/* Welcome Section */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          Welcome back, {user?.first_name}! 👋
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          {currentTime.toLocaleDateString('en-US', { 
            weekday: 'long', 
            year: 'numeric', 
            month: 'long', 
            day: 'numeric' 
          })} • {currentTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </p>
      </div>

      {/* Post Statistics Section */}
      <div className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
              Post Statistics
            </h2>
            <p className="text-gray-600 dark:text-gray-400 mt-1">
              Track your content performance over time
            </p>
          </div>
          
          {/* Filters */}
          <div className="flex items-center gap-3">
            {/* Date Range Selector */}
            <div className="flex items-center gap-2">
              <CalendarIcon className="w-4 h-4 text-gray-500" />
              <select
                value={dateRange}
                onChange={(e) => setDateRange(Number(e.target.value))}
                className="px-3 py-2 border border-gray-300 rounded-lg bg-white dark:bg-gray-800 dark:border-gray-700 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value={7}>Last 7 days</option>
                <option value={30}>Last 30 days</option>
                <option value={90}>Last 90 days</option>
                <option value={365}>Last year</option>
              </select>
            </div>
            
            {/* Platform Filter */}
            <div className="flex items-center gap-2">
              <Share2 className="w-4 h-4 text-gray-500" />
              <select
                value={selectedPlatform}
                onChange={(e) => setSelectedPlatform(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-lg bg-white dark:bg-gray-800 dark:border-gray-700 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Platforms</option>
                <option value="facebook">Facebook</option>
                <option value="instagram">Instagram</option>
                <option value="twitter">Twitter</option>
              </select>
            </div>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
          <Card className="bg-gradient-to-br from-purple-500 to-purple-600 text-white border-0 shadow-lg">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-purple-100 text-sm font-medium">Total Posts</p>
                  <p className="text-3xl font-bold mt-2">
                    {statsLoading ? '...' : (postStats?.total_posts || 0)}
                  </p>
                </div>
                <FileText className="w-8 h-8 text-purple-200" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-green-500 to-green-600 text-white border-0 shadow-lg">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-green-100 text-sm font-medium">Published</p>
                  <p className="text-3xl font-bold mt-2">
                    {statsLoading ? '...' : (postStats?.published_posts || 0)}
                  </p>
                </div>
                <CheckCircle2 className="w-8 h-8 text-green-200" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-blue-500 to-blue-600 text-white border-0 shadow-lg">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-blue-100 text-sm font-medium">Scheduled</p>
                  <p className="text-3xl font-bold mt-2">
                    {statsLoading ? '...' : (postStats?.scheduled_posts || 0)}
                  </p>
                </div>
                <Clock className="w-8 h-8 text-blue-200" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-gray-500 to-gray-600 text-white border-0 shadow-lg">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-100 text-sm font-medium">Drafts</p>
                  <p className="text-3xl font-bold mt-2">
                    {statsLoading ? '...' : (postStats?.draft_posts || 0)}
                  </p>
                </div>
                <FileText className="w-8 h-8 text-gray-200" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-red-500 to-red-600 text-white border-0 shadow-lg">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-red-100 text-sm font-medium">Failed</p>
                  <p className="text-3xl font-bold mt-2">
                    {statsLoading ? '...' : (postStats?.failed_posts || 0)}
                  </p>
                </div>
                <XCircle className="w-8 h-8 text-red-200" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Line Chart - Daily Trends */}
          <Card className="bg-white/80 dark:bg-gray-900/80 backdrop-blur-xl border-0 shadow-xl">
            <CardHeader>
              <CardTitle className="text-lg text-gray-900 dark:text-white flex items-center gap-2">
                <TrendingUp className="w-5 h-5" />
                Daily Post Activity
              </CardTitle>
              <CardDescription>
                Posts created over the last {dateRange} days
              </CardDescription>
            </CardHeader>
            <CardContent>
              {statsLoading ? (
                <div className="h-64 flex items-center justify-center">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
                </div>
              ) : (
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis 
                      dataKey="date" 
                      stroke="#6b7280"
                      style={{ fontSize: '12px' }}
                    />
                    <YAxis 
                      stroke="#6b7280"
                      style={{ fontSize: '12px' }}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: 'white', 
                        border: '1px solid #e5e7eb',
                        borderRadius: '8px'
                      }}
                    />
                    <Legend />
                    <Line 
                      type="monotone" 
                      dataKey="published" 
                      stroke={COLORS.published} 
                      strokeWidth={2}
                      name="Published"
                      dot={{ r: 4 }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="scheduled" 
                      stroke={COLORS.scheduled} 
                      strokeWidth={2}
                      name="Scheduled"
                      dot={{ r: 4 }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="draft" 
                      stroke={COLORS.draft} 
                      strokeWidth={2}
                      name="Draft"
                      dot={{ r: 4 }}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="failed" 
                      stroke={COLORS.failed} 
                      strokeWidth={2}
                      name="Failed"
                      dot={{ r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>

          {/* Bar Chart - Status Distribution */}
          <Card className="bg-white/80 dark:bg-gray-900/80 backdrop-blur-xl border-0 shadow-xl">
            <CardHeader>
              <CardTitle className="text-lg text-gray-900 dark:text-white flex items-center gap-2">
                <BarChart3 className="w-5 h-5" />
                Status Distribution
              </CardTitle>
              <CardDescription>
                Breakdown of posts by status
              </CardDescription>
            </CardHeader>
            <CardContent>
              {statsLoading ? (
                <div className="h-64 flex items-center justify-center">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
                </div>
              ) : (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                    <XAxis 
                      dataKey="date" 
                      stroke="#6b7280"
                      style={{ fontSize: '12px' }}
                    />
                    <YAxis 
                      stroke="#6b7280"
                      style={{ fontSize: '12px' }}
                    />
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: 'white', 
                        border: '1px solid #e5e7eb',
                        borderRadius: '8px'
                      }}
                    />
                    <Legend />
                    <Bar dataKey="published" stackId="a" fill={COLORS.published} name="Published" />
                    <Bar dataKey="scheduled" stackId="a" fill={COLORS.scheduled} name="Scheduled" />
                    <Bar dataKey="draft" stackId="a" fill={COLORS.draft} name="Draft" />
                    <Bar dataKey="failed" stackId="a" fill={COLORS.failed} name="Failed" />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>

          {/* Pie Chart - Overall Distribution */}
          {pieChartData.length > 0 && (
            <Card className="bg-white/80 dark:bg-gray-900/80 backdrop-blur-xl border-0 shadow-xl lg:col-span-2">
              <CardHeader>
                <CardTitle className="text-lg text-gray-900 dark:text-white flex items-center gap-2">
                  <BarChart3 className="w-5 h-5" />
                  Overall Status Overview
                </CardTitle>
                <CardDescription>
                  Total posts distribution by status
                </CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={pieChartData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={(props: any) => {
                        const { name, percent } = props;
                        return `${name}: ${(percent * 100).toFixed(0)}%`;
                      }}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {pieChartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip 
                      contentStyle={{ 
                        backgroundColor: 'white', 
                        border: '1px solid #e5e7eb',
                        borderRadius: '8px'
                      }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Platform Statistics */}
        {postStats?.platform_stats && Object.keys(postStats.platform_stats).length > 0 && (
          <Card className="bg-white/80 dark:bg-gray-900/80 backdrop-blur-xl border-0 shadow-xl mt-6">
            <CardHeader>
              <CardTitle className="text-lg text-gray-900 dark:text-white flex items-center gap-2">
                <Share2 className="w-5 h-5" />
                Platform Performance
              </CardTitle>
              <CardDescription>
                Posts distribution across social media platforms
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {Object.entries(postStats.platform_stats).map(([platform, stats]) => {
                  const platformName = platform.charAt(0).toUpperCase() + platform.slice(1).toLowerCase();
                  const platformColors: Record<string, { bg: string; text: string; icon: any }> = {
                    facebook: { bg: 'from-blue-500 to-blue-600', text: 'text-blue-100', icon: Facebook },
                    instagram: { bg: 'from-pink-500 to-purple-600', text: 'text-pink-100', icon: Instagram },
                    twitter: { bg: 'from-sky-400 to-sky-500', text: 'text-sky-100', icon: Share2 },
                  };
                  
                  const platformConfig = platformColors[platform.toLowerCase()] || {
                    bg: 'from-gray-500 to-gray-600',
                    text: 'text-gray-100',
                    icon: Share2
                  };
                  
                  const IconComponent = platformConfig.icon;
                  const publishRate = stats.total > 0 ? ((stats.published / stats.total) * 100).toFixed(0) : 0;
                  
                  return (
                    <Card key={platform} className={`bg-gradient-to-br ${platformConfig.bg} text-white border-0 shadow-lg`}>
                      <CardContent className="p-6">
                        <div className="flex items-center justify-between mb-4">
                          <div className="flex items-center gap-3">
                            <div className={`p-2 rounded-lg bg-white/20 ${platformConfig.text}`}>
                              <IconComponent className="w-6 h-6" />
                            </div>
                            <div>
                              <h3 className="font-bold text-lg">{platformName}</h3>
                              <p className="text-xs opacity-90">Platform</p>
                            </div>
                          </div>
                        </div>
                        <div className="space-y-3">
                          <div className="flex justify-between items-center">
                            <span className="text-sm opacity-90">Total Posts</span>
                            <span className="text-2xl font-bold">{stats.total}</span>
                          </div>
                          <div className="flex justify-between items-center">
                            <span className="text-sm opacity-90">Published</span>
                            <span className="text-xl font-semibold">{stats.published}</span>
                          </div>
                          <div className="pt-2 border-t border-white/20">
                            <div className="flex justify-between items-center mb-1">
                              <span className="text-xs opacity-90">Success Rate</span>
                              <span className="text-sm font-semibold">{publishRate}%</span>
                            </div>
                            <div className="w-full bg-white/20 rounded-full h-2">
                              <div 
                                className="bg-white rounded-full h-2 transition-all duration-500"
                                style={{ width: `${publishRate}%` }}
                              ></div>
                            </div>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Feature Cards */}
      <div>
        <div className="flex items-center justify-between mb-8">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Features & Tools
          </h2>
          <Badge variant="outline" className="text-xs">
            {features.filter(f => f.status === 'available').length} of {features.length} available
          </Badge>
        </div>
        
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature) => (
            <Card 
              key={feature.id}
              className={`
                bg-white/80 dark:bg-gray-900/80 backdrop-blur-xl border-0 shadow-xl 
                transition-all duration-300 transform hover:scale-105
                ${feature.status === 'available' 
                  ? 'hover:shadow-2xl cursor-pointer' 
                  : 'opacity-75 cursor-not-allowed'
                }
              `}
              onClick={() => handleFeatureClick(feature)}
            >
              <CardHeader className="relative">
                <div className={`w-14 h-14 bg-gradient-to-br ${feature.color} rounded-xl flex items-center justify-center mb-4 shadow-lg text-white`}>
                  <feature.icon size={24} />
                </div>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <CardTitle className="text-gray-900 dark:text-white text-lg">
                      {feature.title}
                    </CardTitle>
                    <CardDescription className="text-gray-600 dark:text-gray-300 text-sm mt-2">
                      {feature.description}
                    </CardDescription>
                  </div>
                  <Badge 
                    variant={feature.status === 'available' ? 'default' : 'secondary'}
                    className="text-xs ml-2"
                  >
                    {feature.status === 'available' ? 'Ready' : 'Soon'}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <Button 
                  className={`
                    w-full bg-gradient-to-r ${feature.color} 
                    hover:bg-gradient-to-r hover:${feature.hoverColor}
                    disabled:opacity-50 disabled:cursor-not-allowed
                    transition-all duration-200
                  `}
                  disabled={feature.status !== 'available'}
                  onClick={(e) => {
                    e.stopPropagation();
                    handleFeatureClick(feature);
                  }}
                >
                  {feature.status === 'available' ? 'Open' : 'Coming Soon'}
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}

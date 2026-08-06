import React from 'react'
import { NavLink } from 'react-router-dom'
import {
  Home, Search, FileText, Settings, TrendingUp, Users,
  BarChart3, Globe, BrainCircuit
} from 'lucide-react'

const navigation = [
  { name: 'Home', path: '/', icon: Home },
  { name: 'Analysis', path: '/analysis', icon: Search },
  { name: 'Reports', path: '/reports', icon: FileText },
  { name: 'Settings', path: '/settings', icon: Settings },
]

export default function Sidebar() {
  return (
    <div className="w-64 bg-dark-900 border-r border-dark-800 flex flex-col">
      {/* Logo */}
      <div className="h-16 flex items-center px-6 border-b border-dark-800">
        <BrainCircuit className="w-7 h-7 text-primary-500" />
        <span className="ml-3 text-lg font-bold text-dark-100">
          Intel<span className="text-primary-500">AI</span>
        </span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-6 space-y-1">
        {navigation.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200 ${
                  isActive
                    ? 'bg-primary-600/10 text-primary-400 font-medium'
                    : 'text-dark-400 hover:text-dark-200 hover:bg-dark-800'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span>{item.name}</span>
            </NavLink>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-dark-800 text-xs text-dark-500">
        <p className="flex items-center gap-2">
          <Globe className="w-3.5 h-3.5" />
          AI Company Intelligence
        </p>
        <p className="mt-1">v1.0.0</p>
      </div>
    </div>
  )
}

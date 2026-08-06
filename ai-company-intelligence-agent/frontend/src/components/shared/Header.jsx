import React from 'react'
import { useLocation } from 'react-router-dom'
import { Bell, HelpCircle, User } from 'lucide-react'

const routeTitles = {
  '/': 'Dashboard',
  '/analysis': 'Company Analysis',
  '/reports': 'Intelligence Reports',
  '/settings': 'Settings',
}

export default function Header() {
  const location = useLocation()
  const title = routeTitles[location.pathname] || 'Dashboard'

  return (
    <header className="h-16 bg-dark-900 border-b border-dark-800 flex items-center justify-between px-6">
      {/* Title */}
      <h1 className="text-xl font-semibold text-dark-100">{title}</h1>

      {/* Actions */}
      <div className="flex items-center gap-3">
        <button className="p-2 text-dark-400 hover:text-dark-200 hover:bg-dark-800 rounded-lg transition-colors">
          <HelpCircle className="w-5 h-5" />
        </button>
        <button className="p-2 text-dark-400 hover:text-dark-200 hover:bg-dark-800 rounded-lg transition-colors relative">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-primary-500 rounded-full"></span>
        </button>
        <button className="flex items-center gap-2 px-3 py-1.5 text-dark-300 hover:text-dark-100 hover:bg-dark-800 rounded-lg transition-colors">
          <User className="w-5 h-5" />
          <span className="text-sm font-medium">Admin</span>
        </button>
      </div>
    </header>
  )
}

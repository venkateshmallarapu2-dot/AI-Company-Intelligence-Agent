import React from 'react'
import { Routes, Route } from 'react-router-dom'
import Sidebar from './components/shared/Sidebar'
import Header from './components/shared/Header'
import Home from './pages/Home'
import Analysis from './pages/Analysis'
import Reports from './pages/Reports'
import Settings from './pages/Settings'

export default function App() {
  return (
    <div className="flex h-screen bg-dark-950 overflow-hidden">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <Header />
        <main className="flex-1 overflow-auto">
          <Routes>
            <Route path="/"         element={<Home />} />
            <Route path="/analysis" element={<Analysis />} />
            <Route path="/reports"  element={<Reports />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}

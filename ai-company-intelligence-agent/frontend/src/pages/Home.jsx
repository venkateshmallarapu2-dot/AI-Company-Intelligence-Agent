import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Search, TrendingUp, Users, FileText, Upload } from 'lucide-react'
import { useDispatch } from 'react-redux'
import { setCompanyName } from '../store/slices/analysisSlice'

export default function Home() {
  const navigate = useNavigate()
  const dispatch = useDispatch()
  const [searchQuery, setSearchQuery] = useState('')

  const handleSearch = (e) => {
    e.preventDefault()
    if (searchQuery.trim()) {
      dispatch(setCompanyName(searchQuery))
      navigate('/analysis')
    }
  }

  const features = [
    {
      icon: TrendingUp,
      title: 'Financial Analysis',
      description: 'Real-time financial metrics, market cap, revenue, and growth analysis',
      color: 'text-emerald-400',
    },
    {
      icon: Users,
      title: 'Competitor Intelligence',
      description: 'Identify and compare competitors, market positioning, and strategies',
      color: 'text-primary-400',
    },
    {
      icon: FileText,
      title: 'Automated Reports',
      description: 'Professional business intelligence reports with SWOT and recommendations',
      color: 'text-amber-400',
    },
    {
      icon: Upload,
      title: 'Document Analysis',
      description: 'Upload PDFs and documents for RAG-powered Q&A and insights',
      color: 'text-violet-400',
    },
  ]

  return (
    <div className="px-8 py-8 max-w-7xl mx-auto">
      {/* Hero Section */}
      <div className="text-center mb-12 mt-8">
        <h1 className="text-4xl font-bold text-dark-50 mb-4">
          AI-Powered Company Intelligence
        </h1>
        <p className="text-xl text-dark-400 mb-8 max-w-2xl mx-auto">
          Research, analyze, and generate comprehensive business intelligence reports
          using autonomous AI agents and real-time data
        </p>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="max-w-2xl mx-auto">
          <div className="relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-dark-500" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Enter company name to analyze (e.g., Tesla, Microsoft, OpenAI)"
              className="input-field pl-12 py-4 text-lg"
            />
            <button
              type="submit"
              className="absolute right-2 top-1/2 -translate-y-1/2 btn-primary"
            >
              Analyze
            </button>
          </div>
        </form>
      </div>

      {/* Features Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-12">
        {features.map((feature, i) => {
          const Icon = feature.icon
          return (
            <div key={i} className="card p-6 hover:border-dark-700 transition-colors">
              <Icon className={`w-10 h-10 ${feature.color} mb-4`} />
              <h3 className="text-lg font-semibold text-dark-100 mb-2">
                {feature.title}
              </h3>
              <p className="text-dark-400 text-sm">{feature.description}</p>
            </div>
          )
        })}
      </div>

      {/* Example Companies */}
      <div className="card p-6">
        <h3 className="text-lg font-semibold text-dark-100 mb-4">
          Try analyzing these companies:
        </h3>
        <div className="flex flex-wrap gap-2">
          {['Tesla', 'Apple', 'Microsoft', 'OpenAI', 'Nvidia', 'Amazon', 'Google'].map(
            (company) => (
              <button
                key={company}
                onClick={() => {
                  dispatch(setCompanyName(company))
                  navigate('/analysis')
                }}
                className="px-4 py-2 bg-dark-800 hover:bg-dark-700 text-dark-200 rounded-lg transition-colors text-sm font-medium"
              >
                {company}
              </button>
            )
          )}
        </div>
      </div>
    </div>
  )
}

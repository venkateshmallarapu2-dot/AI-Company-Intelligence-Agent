import React, { useState } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { runAnalysis, setCompanyName } from '../store/slices/analysisSlice'
import { Search, Loader, CheckCircle, AlertCircle } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { toast } from 'react-hot-toast'

export default function Analysis() {
  const dispatch = useDispatch()
  const { companyName, result, status, error } = useSelector((state) => state.analysis)
  const [localQuery, setLocalQuery] = useState(companyName)

  const handleAnalyze = async (e) => {
    e.preventDefault()
    if (!localQuery.trim()) {
      toast.error('Please enter a company name')
      return
    }
    dispatch(setCompanyName(localQuery))
    toast.promise(
      dispatch(runAnalysis({
        companyName: localQuery,
        analysisTypes: ['general'],
        includeCompetitors: true,
      })).unwrap(),
      {
        loading: 'Analyzing company...',
        success: 'Analysis complete!',
        error: (err) => `Analysis failed: ${err}`,
      }
    )
  }

  return (
    <div className="px-8 py-6 max-w-7xl mx-auto">
      {/* Search Bar */}
      <form onSubmit={handleAnalyze} className="mb-6">
        <div className="relative">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-dark-500" />
          <input
            type="text"
            value={localQuery}
            onChange={(e) => setLocalQuery(e.target.value)}
            placeholder="Enter company name"
            className="input-field pl-12"
            disabled={status === 'loading'}
          />
          <button
            type="submit"
            disabled={status === 'loading'}
            className="absolute right-2 top-1/2 -translate-y-1/2 btn-primary flex items-center gap-2"
          >
            {status === 'loading' ? (
              <>
                <Loader className="w-4 h-4 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Search className="w-4 h-4" />
                Analyze
              </>
            )}
          </button>
        </div>
      </form>

      {/* Status Messages */}
      {status === 'loading' && (
        <div className="card p-6 text-center">
          <Loader className="w-8 h-8 animate-spin text-primary-500 mx-auto mb-3" />
          <p className="text-dark-300">Running multi-agent analysis...</p>
          <p className="text-dark-500 text-sm mt-2">
            This may take 1-2 minutes
          </p>
        </div>
      )}

      {error && (
        <div className="card p-6 flex items-center gap-3 border-red-800 bg-red-900/10">
          <AlertCircle className="w-6 h-6 text-red-400 flex-shrink-0" />
          <div>
            <p className="font-medium text-red-400">Analysis Failed</p>
            <p className="text-sm text-dark-400 mt-1">{error}</p>
          </div>
        </div>
      )}

      {/* Results */}
      {result && status === 'completed' && (
        <div className="space-y-6">
          {/* Header */}
          <div className="card p-6 flex items-center justify-between">
            <div>
              <h2 className="text-2xl font-bold text-dark-100 mb-1">
                {result.company_name}
              </h2>
              <div className="flex items-center gap-2 text-sm text-dark-400">
                <CheckCircle className="w-4 h-4 text-emerald-400" />
                <span>Analysis completed</span>
              </div>
            </div>
          </div>

          {/* Research Summary */}
          {result.research && (
            <div className="card p-6">
              <h3 className="section-title mb-4">Company Overview</h3>
              <div className="prose-dark text-sm">
                {result.research.summary?.slice(0, 800)}...
              </div>
            </div>
          )}

          {/* Financial Metrics */}
          {result.financial?.metrics && (
            <div className="card p-6">
              <h3 className="section-title mb-4">Financial Metrics</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {Object.entries(result.financial.metrics)
                  .filter(([k, v]) => v)
                  .slice(0, 8)
                  .map(([key, value]) => (
                    <div key={key} className="bg-dark-800 p-4 rounded-lg">
                      <p className="text-xs text-dark-500 mb-1">
                        {key.replace(/_/g, ' ').toUpperCase()}
                      </p>
                      <p className="text-lg font-semibold text-dark-100">{value}</p>
                    </div>
                  ))}
              </div>
            </div>
          )}

          {/* Sentiment */}
          {result.sentiment && (
            <div className="card p-6">
              <h3 className="section-title mb-4">Sentiment Analysis</h3>
              <div className="flex items-center gap-4 mb-4">
                <div className="px-4 py-2 bg-dark-800 rounded-lg">
                  <span className="text-sm text-dark-400">Overall: </span>
                  <span className={`font-semibold ${
                    result.sentiment.overall_sentiment === 'positive'
                      ? 'text-emerald-400'
                      : result.sentiment.overall_sentiment === 'negative'
                      ? 'text-red-400'
                      : 'text-amber-400'
                  }`}>
                    {result.sentiment.overall_sentiment?.toUpperCase()}
                  </span>
                </div>
              </div>
              <p className="text-sm text-dark-300">
                {result.sentiment.summary}
              </p>
            </div>
          )}

          {/* Full Report */}
          {result.report?.full_report_markdown && (
            <div className="card p-6">
              <h3 className="section-title mb-4">Intelligence Report</h3>
              <div className="prose-dark text-sm">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {result.report.full_report_markdown.slice(0, 3000)}...
                </ReactMarkdown>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

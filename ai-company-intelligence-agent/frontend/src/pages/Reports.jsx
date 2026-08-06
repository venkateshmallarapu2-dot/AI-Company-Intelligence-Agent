import React from 'react'
import { useSelector } from 'react-redux'
import { FileText, Clock, Building2 } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

export default function Reports() {
  const { result, analysisHistory } = useSelector((state) => state.analysis)

  if (!result?.report) {
    return (
      <div className="px-8 py-8 max-w-7xl mx-auto">
        <div className="card p-12 text-center">
          <FileText className="w-12 h-12 text-dark-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-dark-300 mb-2">No Report Available</h3>
          <p className="text-dark-500">
            Run a company analysis first to generate an intelligence report.
          </p>
        </div>

        {/* History */}
        {analysisHistory.length > 0 && (
          <div className="mt-8">
            <h3 className="text-lg font-semibold text-dark-100 mb-4">Recent Analyses</h3>
            <div className="space-y-3">
              {analysisHistory.map((item) => (
                <div key={item.id} className="card p-4 flex items-center gap-4">
                  <Building2 className="w-8 h-8 text-primary-400" />
                  <div className="flex-1">
                    <p className="font-medium text-dark-200">{item.companyName}</p>
                    <p className="text-xs text-dark-500 flex items-center gap-1 mt-1">
                      <Clock className="w-3 h-3" />
                      {new Date(item.timestamp).toLocaleString()}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    )
  }

  const report = result.report

  return (
    <div className="px-8 py-6 max-w-7xl mx-auto">
      {/* SWOT Analysis */}
      {report.swot_analysis && (
        <div className="card p-6 mb-6">
          <h3 className="section-title mb-4">SWOT Analysis</h3>
          <div className="grid grid-cols-2 gap-4">
            {[
              { key: 'strengths', label: 'Strengths', color: 'border-emerald-700', headerColor: 'bg-emerald-900/30 text-emerald-400' },
              { key: 'weaknesses', label: 'Weaknesses', color: 'border-amber-700', headerColor: 'bg-amber-900/30 text-amber-400' },
              { key: 'opportunities', label: 'Opportunities', color: 'border-primary-700', headerColor: 'bg-primary-900/30 text-primary-400' },
              { key: 'threats', label: 'Threats', color: 'border-red-700', headerColor: 'bg-red-900/30 text-red-400' },
            ].map((quadrant) => (
              <div key={quadrant.key} className={`border ${quadrant.color} rounded-xl overflow-hidden`}>
                <div className={`${quadrant.headerColor} px-4 py-2 font-semibold`}>
                  {quadrant.label}
                </div>
                <ul className="p-4 space-y-2">
                  {(report.swot_analysis[quadrant.key] || []).map((item, i) => (
                    <li key={i} className="text-sm text-dark-300 flex items-start gap-2">
                      <span className="text-dark-600 mt-1">•</span>
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {report.recommendations && report.recommendations.length > 0 && (
        <div className="card p-6 mb-6">
          <h3 className="section-title mb-4">Strategic Recommendations</h3>
          <div className="space-y-3">
            {report.recommendations.map((rec, i) => (
              <div key={i} className="flex items-start gap-3 p-3 bg-dark-800 rounded-lg">
                <span className="w-6 h-6 rounded-full bg-primary-600/20 text-primary-400 text-xs font-bold flex items-center justify-center flex-shrink-0 mt-0.5">
                  {i + 1}
                </span>
                <p className="text-sm text-dark-300">{rec}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Full Report */}
      <div className="card p-6">
        <h3 className="section-title mb-4">Full Intelligence Report</h3>
        <div className="prose-dark text-sm max-w-none">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {report.full_report_markdown}
          </ReactMarkdown>
        </div>
      </div>
    </div>
  )
}

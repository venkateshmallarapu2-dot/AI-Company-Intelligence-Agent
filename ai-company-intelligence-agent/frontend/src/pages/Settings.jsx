import React, { useState } from 'react'
import { Save, Key, Database, Cpu, Globe } from 'lucide-react'
import { toast } from 'react-hot-toast'

export default function Settings() {
  const [settings, setSettings] = useState({
    llmProvider: 'openai',
    openaiApiKey: '',
    anthropicApiKey: '',
    vectorStore: 'faiss',
    newsApiKey: '',
    serperApiKey: '',
  })

  const handleSave = () => {
    // In production these would be saved to the backend
    toast.success('Settings saved (configure via .env file on backend)')
  }

  const handleChange = (key, value) => {
    setSettings((prev) => ({ ...prev, [key]: value }))
  }

  return (
    <div className="px-8 py-6 max-w-3xl mx-auto">
      <div className="space-y-6">
        {/* LLM Configuration */}
        <div className="card p-6">
          <div className="flex items-center gap-2 mb-4">
            <Cpu className="w-5 h-5 text-primary-400" />
            <h3 className="font-semibold text-dark-100">LLM Configuration</h3>
          </div>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-dark-300 mb-1">
                LLM Provider
              </label>
              <select
                value={settings.llmProvider}
                onChange={(e) => handleChange('llmProvider', e.target.value)}
                className="input-field"
              >
                <option value="openai">OpenAI (GPT-4)</option>
                <option value="anthropic">Anthropic (Claude)</option>
                <option value="ollama">Ollama (Local)</option>
              </select>
            </div>
            {settings.llmProvider === 'openai' && (
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-1">
                  <Key className="w-3.5 h-3.5 inline mr-1" />
                  OpenAI API Key
                </label>
                <input
                  type="password"
                  value={settings.openaiApiKey}
                  onChange={(e) => handleChange('openaiApiKey', e.target.value)}
                  placeholder="sk-..."
                  className="input-field font-mono"
                />
              </div>
            )}
            {settings.llmProvider === 'anthropic' && (
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-1">
                  <Key className="w-3.5 h-3.5 inline mr-1" />
                  Anthropic API Key
                </label>
                <input
                  type="password"
                  value={settings.anthropicApiKey}
                  onChange={(e) => handleChange('anthropicApiKey', e.target.value)}
                  placeholder="sk-ant-..."
                  className="input-field font-mono"
                />
              </div>
            )}
          </div>
        </div>

        {/* Vector Store */}
        <div className="card p-6">
          <div className="flex items-center gap-2 mb-4">
            <Database className="w-5 h-5 text-primary-400" />
            <h3 className="font-semibold text-dark-100">Vector Store</h3>
          </div>
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-1">
              Vector DB Provider
            </label>
            <select
              value={settings.vectorStore}
              onChange={(e) => handleChange('vectorStore', e.target.value)}
              className="input-field"
            >
              <option value="faiss">FAISS (Local, faster)</option>
              <option value="chroma">ChromaDB (Persistent)</option>
            </select>
          </div>
        </div>

        {/* External APIs */}
        <div className="card p-6">
          <div className="flex items-center gap-2 mb-4">
            <Globe className="w-5 h-5 text-primary-400" />
            <h3 className="font-semibold text-dark-100">External API Keys</h3>
          </div>
          <p className="text-sm text-dark-400 mb-4">
            Configure API keys in your backend <code className="bg-dark-800 px-1.5 py-0.5 rounded text-dark-200">.env</code> file.
          </p>
          <div className="space-y-3 text-sm text-dark-400">
            {[
              { key: 'SERPER_API_KEY', desc: 'Google Search (serper.dev)' },
              { key: 'NEWSAPI_KEY', desc: 'News articles (newsapi.org)' },
              { key: 'ALPHA_VANTAGE_KEY', desc: 'Financial data (alphavantage.co)' },
              { key: 'FINNHUB_API_KEY', desc: 'Stock data (finnhub.io)' },
            ].map((api) => (
              <div key={api.key} className="flex items-center justify-between p-3 bg-dark-800 rounded-lg">
                <span className="font-mono text-dark-200">{api.key}</span>
                <span className="text-dark-500">{api.desc}</span>
              </div>
            ))}
          </div>
        </div>

        <button onClick={handleSave} className="btn-primary flex items-center gap-2 w-full justify-center">
          <Save className="w-4 h-4" />
          Save Settings
        </button>
      </div>
    </div>
  )
}

/**
 * Utility functions for formatting data in the frontend
 */

export function formatCurrency(value, currency = 'USD') {
  if (!value || isNaN(value)) return 'N/A'
  
  const num = parseFloat(value)
  
  if (Math.abs(num) >= 1e12) {
    return `$${(num / 1e12).toFixed(2)}T`
  } else if (Math.abs(num) >= 1e9) {
    return `$${(num / 1e9).toFixed(2)}B`
  } else if (Math.abs(num) >= 1e6) {
    return `$${(num / 1e6).toFixed(2)}M`
  } else if (Math.abs(num) >= 1e3) {
    return `$${(num / 1e3).toFixed(2)}K`
  }
  return `$${num.toFixed(2)}`
}

export function formatPercentage(value) {
  if (!value || isNaN(value)) return 'N/A'
  const num = parseFloat(value)
  return `${num >= 0 ? '+' : ''}${num.toFixed(2)}%`
}

export function formatNumber(value, decimals = 2) {
  if (!value || isNaN(value)) return 'N/A'
  const num = parseFloat(value)
  return num.toLocaleString('en-US', { maximumFractionDigits: decimals })
}

export function formatDate(dateString) {
  if (!dateString) return 'N/A'
  try {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    })
  } catch {
    return 'Invalid Date'
  }
}

export function formatDateTime(dateString) {
  if (!dateString) return 'N/A'
  try {
    const date = new Date(dateString)
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return 'Invalid Date'
  }
}

export function truncateText(text, maxLength = 100) {
  if (!text || text.length <= maxLength) return text
  return text.slice(0, maxLength) + '...'
}

export function getSentimentColor(sentiment) {
  const s = sentiment?.toLowerCase()
  if (s === 'positive') return 'text-emerald-400'
  if (s === 'negative') return 'text-red-400'
  return 'text-amber-400'
}

export function getSentimentBadge(sentiment) {
  const s = sentiment?.toLowerCase()
  if (s === 'positive') return 'badge-green'
  if (s === 'negative') return 'badge-red'
  return 'badge-yellow'
}

export function getStatusColor(status) {
  switch (status) {
    case 'completed':
    case 'success':
      return 'text-emerald-400'
    case 'loading':
    case 'pending':
    case 'streaming':
      return 'text-primary-400'
    case 'error':
    case 'failed':
      return 'text-red-400'
    default:
      return 'text-dark-400'
  }
}

export default {
  formatCurrency,
  formatPercentage,
  formatNumber,
  formatDate,
  formatDateTime,
  truncateText,
  getSentimentColor,
  getSentimentBadge,
  getStatusColor,
}

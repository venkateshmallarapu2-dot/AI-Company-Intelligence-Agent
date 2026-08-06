import React from 'react'
import { clsx } from 'clsx'

export function LoadingSpinner({ size = 'md', className = '' }) {
  const sizes = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-10 h-10',
    xl: 'w-14 h-14',
  }

  return (
    <div
      className={clsx(
        'animate-spin rounded-full border-2 border-dark-700 border-t-primary-500',
        sizes[size],
        className
      )}
      role="status"
      aria-label="Loading"
    />
  )
}

export function FullPageLoader({ message = 'Loading...' }) {
  return (
    <div className="flex flex-col items-center justify-center h-64 gap-4">
      <LoadingSpinner size="lg" />
      <p className="text-dark-400 text-sm">{message}</p>
    </div>
  )
}

export function TypingIndicator() {
  return (
    <div className="flex items-center gap-1.5 px-4 py-3">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className="typing-dot w-2 h-2 bg-dark-400 rounded-full"
          style={{ animationDelay: `${i * 0.2}s` }}
        />
      ))}
    </div>
  )
}

export default LoadingSpinner

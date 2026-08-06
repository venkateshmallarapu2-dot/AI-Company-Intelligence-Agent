import React, { useState, useRef, useEffect } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { sendMessage, addMessage, clearChat } from '../../store/slices/chatSlice'
import MessageBubble from './MessageBubble'
import ChatInput from './ChatInput'
import { TypingIndicator } from '../shared/LoadingSpinner'
import { Trash2, BrainCircuit } from 'lucide-react'

export default function ChatInterface({ companyContext }) {
  const dispatch = useDispatch()
  const { messages, isLoading, sessionId } = useSelector((state) => state.chat)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  const handleSend = async (text) => {
    // Add user message immediately
    dispatch(addMessage({ role: 'user', content: text }))

    // Send to API
    await dispatch(
      sendMessage({
        message: text,
        sessionId,
        companyContext: companyContext || '',
        history: messages.slice(-10).map((m) => ({ role: m.role, content: m.content })),
      })
    )
  }

  return (
    <div className="flex flex-col h-full">
      {/* Chat Header */}
      <div className="px-4 py-3 border-b border-dark-800 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <BrainCircuit className="w-5 h-5 text-primary-400" />
          <span className="font-medium text-dark-200">AI Intelligence Chat</span>
        </div>
        {messages.length > 0 && (
          <button
            onClick={() => dispatch(clearChat())}
            className="p-1.5 text-dark-500 hover:text-dark-300 hover:bg-dark-800 rounded transition-colors"
            aria-label="Clear chat"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center py-12">
            <BrainCircuit className="w-10 h-10 text-dark-700 mx-auto mb-3" />
            <p className="text-dark-500 text-sm">
              Ask anything about {companyContext || 'any company'}
            </p>
            <div className="flex flex-wrap gap-2 justify-center mt-4">
              {[
                'Analyze business strategy',
                'Find competitors',
                'Explain growth drivers',
                'Assess investment risks',
              ].map((q) => (
                <button
                  key={q}
                  onClick={() => handleSend(`${q} ${companyContext ? `for ${companyContext}` : ''}`)}
                  className="px-3 py-1.5 bg-dark-800 hover:bg-dark-700 text-dark-300 rounded-lg text-xs transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-dark-800 rounded-2xl rounded-tl-sm">
              <TypingIndicator />
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t border-dark-800 p-4">
        <ChatInput onSend={handleSend} disabled={isLoading} />
      </div>
    </div>
  )
}

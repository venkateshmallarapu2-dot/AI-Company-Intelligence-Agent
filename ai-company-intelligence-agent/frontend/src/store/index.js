import { configureStore } from '@reduxjs/toolkit'
import chatReducer from './slices/chatSlice'
import analysisReducer from './slices/analysisSlice'

export const store = configureStore({
  reducer: {
    chat: chatReducer,
    analysis: analysisReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        // Ignore non-serializable values in specific paths
        ignoredActions: ['analysis/setResult'],
        ignoredPaths: ['analysis.result.generated_at'],
      },
    }),
})

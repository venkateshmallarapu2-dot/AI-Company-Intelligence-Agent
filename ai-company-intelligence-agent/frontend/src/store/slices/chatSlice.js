import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { apiService } from '../../services/api'

// Async thunk for sending a chat message
export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, sessionId, companyContext, history }, { rejectWithValue }) => {
    try {
      const response = await apiService.chat({
        message,
        session_id: sessionId,
        company_context: companyContext,
        history,
      })
      return response.data
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message)
    }
  }
)

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [],
    sessionId: null,
    companyContext: '',
    isLoading: false,
    error: null,
  },
  reducers: {
    addMessage(state, action) {
      state.messages.push({
        id: Date.now(),
        timestamp: new Date().toISOString(),
        ...action.payload,
      })
    },
    setSessionId(state, action) {
      state.sessionId = action.payload
    },
    setCompanyContext(state, action) {
      state.companyContext = action.payload
    },
    clearChat(state) {
      state.messages = []
      state.sessionId = null
      state.error = null
    },
    clearError(state) {
      state.error = null
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.isLoading = false
        state.sessionId = action.payload.session_id
        state.messages.push({
          id: Date.now(),
          role: 'assistant',
          content: action.payload.response,
          sources: action.payload.sources || [],
          timestamp: new Date().toISOString(),
        })
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
  },
})

export const { addMessage, setSessionId, setCompanyContext, clearChat, clearError } = chatSlice.actions
export default chatSlice.reducer

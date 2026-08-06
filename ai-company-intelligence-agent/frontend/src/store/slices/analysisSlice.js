import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { apiService } from '../../services/api'

export const runAnalysis = createAsyncThunk(
  'analysis/runAnalysis',
  async ({ companyName, analysisTypes, includeCompetitors }, { rejectWithValue }) => {
    try {
      const response = await apiService.analyze({
        company_name: companyName,
        analysis_types: analysisTypes || ['general'],
        include_competitors: includeCompetitors ?? true,
      })
      return response.data
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message)
    }
  }
)

export const uploadDocument = createAsyncThunk(
  'analysis/uploadDocument',
  async ({ file, companyName, documentType }, { rejectWithValue }) => {
    try {
      const formData = new FormData()
      formData.append('file', file)
      if (companyName) formData.append('company_name', companyName)
      if (documentType) formData.append('document_type', documentType)

      const response = await apiService.uploadDocument(formData)
      return response.data
    } catch (error) {
      return rejectWithValue(error.response?.data?.detail || error.message)
    }
  }
)

const analysisSlice = createSlice({
  name: 'analysis',
  initialState: {
    // Current analysis
    companyName: '',
    result: null,
    status: 'idle',      // idle | loading | streaming | completed | error
    progress: [],        // Streaming progress events
    error: null,

    // Documents
    uploadedDocs: [],
    uploadStatus: 'idle',

    // History
    analysisHistory: [],
  },
  reducers: {
    setCompanyName(state, action) {
      state.companyName = action.payload
    },
    addProgressEvent(state, action) {
      state.progress.push(action.payload)
    },
    setStreamingResult(state, action) {
      // Update partial result as streaming comes in
      state.result = { ...state.result, ...action.payload }
    },
    setStatus(state, action) {
      state.status = action.payload
    },
    clearAnalysis(state) {
      state.result = null
      state.status = 'idle'
      state.progress = []
      state.error = null
    },
    clearError(state) {
      state.error = null
    },
  },
  extraReducers: (builder) => {
    // Run analysis
    builder
      .addCase(runAnalysis.pending, (state) => {
        state.status = 'loading'
        state.error = null
        state.progress = []
        state.result = null
      })
      .addCase(runAnalysis.fulfilled, (state, action) => {
        state.status = 'completed'
        state.result = action.payload
        // Add to history
        state.analysisHistory.unshift({
          id: Date.now(),
          companyName: action.payload.company_name,
          timestamp: new Date().toISOString(),
          summary: action.payload.research?.summary?.slice(0, 200),
        })
        if (state.analysisHistory.length > 20) {
          state.analysisHistory.pop()
        }
      })
      .addCase(runAnalysis.rejected, (state, action) => {
        state.status = 'error'
        state.error = action.payload
      })

    // Upload document
    builder
      .addCase(uploadDocument.pending, (state) => {
        state.uploadStatus = 'loading'
      })
      .addCase(uploadDocument.fulfilled, (state, action) => {
        state.uploadStatus = 'completed'
        state.uploadedDocs.unshift(action.payload)
      })
      .addCase(uploadDocument.rejected, (state, action) => {
        state.uploadStatus = 'error'
        state.error = action.payload
      })
  },
})

export const {
  setCompanyName, addProgressEvent, setStreamingResult,
  setStatus, clearAnalysis, clearError
} = analysisSlice.actions

export default analysisSlice.reducer

import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useDispatch, useSelector } from 'react-redux'
import { uploadDocument } from '../../store/slices/analysisSlice'
import { Upload, FileText, CheckCircle, Loader, X } from 'lucide-react'
import { toast } from 'react-hot-toast'

export default function DocumentUpload({ companyName }) {
  const dispatch = useDispatch()
  const { uploadedDocs, uploadStatus } = useSelector((state) => state.analysis)

  const onDrop = useCallback((acceptedFiles) => {
    acceptedFiles.forEach((file) => {
      toast.promise(
        dispatch(uploadDocument({ file, companyName })).unwrap(),
        {
          loading: `Uploading ${file.name}...`,
          success: (result) => `${file.name}: ${result.chunks_created} chunks indexed`,
          error: (err) => `Upload failed: ${err}`,
        }
      )
    })
  }, [dispatch, companyName])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
    },
    maxSize: 50 * 1024 * 1024, // 50MB
  })

  return (
    <div>
      {/* Drop Zone */}
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
          isDragActive
            ? 'border-primary-500 bg-primary-900/10'
            : 'border-dark-700 hover:border-dark-500 hover:bg-dark-800/50'
        }`}
      >
        <input {...getInputProps()} />
        {uploadStatus === 'loading' ? (
          <Loader className="w-10 h-10 text-primary-400 mx-auto mb-3 animate-spin" />
        ) : (
          <Upload className="w-10 h-10 text-dark-600 mx-auto mb-3" />
        )}
        <p className="text-dark-300 font-medium mb-1">
          {isDragActive ? 'Drop files here' : 'Drag & drop or click to upload'}
        </p>
        <p className="text-xs text-dark-500">PDF, DOCX, TXT, CSV, XLSX (max 50MB)</p>
      </div>

      {/* Uploaded Files */}
      {uploadedDocs.length > 0 && (
        <div className="mt-4 space-y-2">
          <p className="text-xs font-medium text-dark-400 uppercase tracking-wide">
            Indexed Documents
          </p>
          {uploadedDocs.map((doc) => (
            <div
              key={doc.document_id}
              className="flex items-center gap-3 p-3 bg-dark-800 rounded-lg"
            >
              <FileText className="w-4 h-4 text-primary-400 flex-shrink-0" />
              <div className="flex-1 min-w-0">
                <p className="text-sm text-dark-200 truncate">{doc.filename}</p>
                <p className="text-xs text-dark-500">{doc.chunks_created} chunks indexed</p>
              </div>
              <CheckCircle className="w-4 h-4 text-emerald-400 flex-shrink-0" />
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

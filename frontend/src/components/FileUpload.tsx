
import { useRef, useState } from 'react'
import { UploadCloud, LoaderCircle } from 'lucide-react'

import {
  uploadDataset,
  getErrorMessage,
} from '../services/api'

interface Props {
  onUploaded: (datasetId: string) => void | Promise<void>
}

export default function FileUpload({ onUploaded }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)

  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  async function handleUpload() {
    if (!file) return

    setError('')
    setSuccess('')

    if (file.size > 10 * 1024 * 1024) {
      setError('Maximum file size is 10 MB.')
      return
    }

    setLoading(true)

    try {
      const response = await uploadDataset(file)

      await onUploaded(response.dataset_id)

      setSuccess(`${file.name} uploaded successfully.`)

      setFile(null)

      if (inputRef.current) {
        inputRef.current.value = ''
      }

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="panel space-y-4">

      <h2 className="font-semibold text-lg">
        Upload dataset
      </h2>

      <button
        type="button"
        disabled={loading}
        onClick={() => inputRef.current?.click()}
        className="w-full rounded-xl border-2 border-dashed
                   border-slate-300 p-6 text-center
                   hover:bg-slate-50"
      >
        <UploadCloud
          size={32}
          className="mx-auto mb-3 text-blue-600"
        />

        <p className="font-medium">
          {file ? file.name : 'Choose a data file'}
        </p>

        <p className="mt-2 text-xs text-slate-500">
          CSV, XLSX, JSON, Parquet, TSV · Max 10 MB
        </p>
      </button>

      <input
        ref={inputRef}
        type="file"
        accept=".csv,.xlsx,.json,.parquet,.tsv"
        className="hidden"
        disabled={loading}
        onChange={event => {
          setFile(event.target.files?.[0] || null)
          setError('')
          setSuccess('')
        }}
      />

      <button
        onClick={handleUpload}
        disabled={!file || loading}
        className="primary-button flex w-full
                   items-center justify-center gap-2"
      >
        {loading && (
          <LoaderCircle
            size={18}
            className="animate-spin"
          />
        )}

        {loading ? 'Uploading...' : 'Upload dataset'}
      </button>

      {error && (
        <p className="error-message text-sm">{error}</p>
      )}

      {success && (
        <p className="success-message text-sm">
          {success}
        </p>
      )}

    </section>
  )
}

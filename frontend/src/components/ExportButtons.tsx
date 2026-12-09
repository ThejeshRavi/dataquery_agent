
import { useState } from 'react'

import {
  Download,
  FileSpreadsheet,
} from 'lucide-react'

import {
  downloadDataset,
  getErrorMessage,
} from '../services/api'

interface Props {
  datasetId: string
  onUseDataset?: (id: string) => void
}

export default function ExportButtons({
  datasetId,
  onUseDataset,
}: Props) {

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleExport(format: 'csv' | 'xlsx') {
    setLoading(true)
    setError('')

    try {
      await downloadDataset(datasetId, format)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="panel space-y-3">

      <h2 className="text-lg font-semibold">
        Export result
      </h2>

      <div className="flex flex-wrap gap-3">

        <button
          disabled={loading}
          className="secondary-button flex items-center gap-2"
          onClick={() => void handleExport('csv')}
        >
          <Download size={18} />
          Download CSV
        </button>

        <button
          disabled={loading}
          className="secondary-button flex items-center gap-2"
          onClick={() => void handleExport('xlsx')}
        >
          <FileSpreadsheet
            size={18}
            className="text-green-600"
          />
          Download Excel
        </button>

        {onUseDataset && (
          <button
            className="primary-button"
            onClick={() => onUseDataset(datasetId)}
          >
            Use result as source
          </button>
        )}

      </div>

      <p className="break-all text-xs text-slate-500">
        Output dataset ID: {datasetId}
      </p>

      {error && (
        <p className="error-message text-sm">{error}</p>
      )}

    </section>
  )
}

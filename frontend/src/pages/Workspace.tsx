
import { useCallback, useEffect, useState } from 'react'

import {
  RefreshCw,
  Sparkles,
} from 'lucide-react'

import FileUpload from '../components/FileUpload'
import DatasetSelector from '../components/DatasetSelector'
import DatasetProfile from '../components/DatasetProfile'
import ChatPanel from '../components/ChatPanel'
import DataTable from '../components/DataTable'
import ReconciliationCard from '../components/ReconciliationCard'
import VerificationReport from '../components/VerificationReport'
import ChangeReport from '../components/ChangeReport'
import ExportButtons from '../components/ExportButtons'

import {
  getDatasets,
  askAgent,
  getErrorMessage,
} from '../services/api'

import type {
  Dataset,
  ChatResponse,
} from '../types'

export default function Workspace() {

  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [datasetId, setDatasetId] = useState('')
  const [lookupId, setLookupId] = useState('')

  const [response, setResponse] =
    useState<ChatResponse | null>(null)

  const [loading, setLoading] = useState(false)
  const [refreshing, setRefreshing] = useState(true)
  const [error, setError] = useState('')

  const refreshDatasets = useCallback(async () => {

    setRefreshing(true)

    try {
      const data = await getDatasets()

      setDatasets(data)

      setDatasetId(current =>
        data.some(dataset => dataset.dataset_id === current)
          ? current
          : data[0]?.dataset_id || ''
      )

      setLookupId(current =>
        data.some(dataset => dataset.dataset_id === current)
          ? current
          : ''
      )

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setRefreshing(false)
    }

  }, [])

  useEffect(() => {
  let active = true

  getDatasets()
    .then(data => {
      if (!active) return

      setDatasets(data)

      setDatasetId(current =>
        data.some(
          dataset => dataset.dataset_id === current
        )
          ? current
          : data[0]?.dataset_id || ''
      )

      setLookupId(current =>
        data.some(
          dataset => dataset.dataset_id === current
        )
          ? current
          : ''
      )
    })
    .catch(err => {
      if (active) {
        setError(getErrorMessage(err))
      }
    })
    .finally(() => {
      if (active) {
        setRefreshing(false)
      }
    })

  return () => {
    active = false
  }
}, [])

  function selectDataset(id: string) {
    setDatasetId(id)

    if (lookupId === id) {
      setLookupId('')
    }

    setResponse(null)
    setError('')
  }

  async function handleUpload(id: string) {
    await refreshDatasets()
    selectDataset(id)
  }

  async function handleAsk(message: string) {

    if (!datasetId || loading) return

    setLoading(true)
    setError('')
    setResponse(null)

    try {

      const result = await askAgent(
        datasetId,
        message,
        lookupId || undefined
      )

      setResponse(result)

      if (result.status === 'success') {
        await refreshDatasets()
      }

    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }

  }

  const result = response?.result

  return (
    <div className="space-y-6">

      <div className="flex flex-wrap items-center
                      justify-between gap-3">

        <div>

          <h1 className="text-3xl font-bold">
            Data workspace
          </h1>

          <p className="mt-1 text-sm text-slate-500">
            Validate, retrieve, transform and reconcile your data.
          </p>

        </div>

        <button
          className="secondary-button flex items-center gap-2"
          disabled={refreshing || loading}
          onClick={() => void refreshDatasets()}
        >

          <RefreshCw
            size={16}
            className={refreshing ? 'animate-spin' : ''}
          />

          Refresh datasets

        </button>

      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      <div className="grid items-start gap-6 xl:grid-cols-[320px_1fr]">

        <aside className="space-y-5">

          <FileUpload
            onUploaded={handleUpload}
          />

          <DatasetSelector
            datasets={datasets}
            selectedId={datasetId}
            lookupId={lookupId}
            onSelect={selectDataset}
            onLookupSelect={setLookupId}
            disabled={loading}
          />

          <div className="panel">

            <p className="text-sm text-slate-500">
              Available datasets
            </p>

            <p className="mt-2 text-3xl font-bold">
              {datasets.length}
            </p>

          </div>

        </aside>

        <div className="min-w-0 space-y-5">

          {datasetId && (
            <DatasetProfile
              key={datasetId}
              datasetId={datasetId}
            />
          )}

          <ChatPanel
            onAsk={handleAsk}
            loading={loading}
            disabled={!datasetId}
          />

          {loading && (
            <div className="panel animate-pulse">

              <div className="flex items-center gap-3">

                <Sparkles className="text-blue-600" />

                <div>
                  <p className="font-medium">
                    Agent is processing your request
                  </p>

                  <p className="mt-1 text-sm text-slate-500">
                    Planning, validating, executing and
                    verifying the requested operation.
                  </p>
                </div>

              </div>

            </div>
          )}

          {response && (

            <section className="panel space-y-3">

              <h2 className="text-lg font-semibold">
                Agent response
              </h2>

              <p className="rounded-lg bg-slate-50 p-3 text-sm">
                {response.message}
              </p>

              <p className="text-sm">
                Status: <strong>{response.status}</strong>
              </p>

              {response.plan && (
                <>
                  <p className="text-sm">
                    Operation: {response.plan.operation}
                  </p>

                  <p className="text-sm text-slate-600">
                    {response.plan.explanation}
                  </p>

                  <details>

                    <summary className="cursor-pointer
                                        text-sm font-medium">
                      View generated operation plan
                    </summary>

                    <pre className="mt-3 max-h-80 overflow-auto
                                    rounded-lg bg-slate-900
                                    p-4 text-xs text-green-300">
                      {JSON.stringify(response.plan, null, 2)}
                    </pre>

                  </details>
                </>
              )}

              {response.error && (
                <div className="error-message text-sm">
                  {response.error}
                </div>
              )}

            </section>

          )}

          {result && (
            <>

              <ReconciliationCard
                data={result.reconciliation}
              />

              <VerificationReport
                data={result.verification}
              />

              <DataTable
                key={result.operation_id || response?.message}
                columns={result.columns}
                records={result.records}
                truncated={result.preview_truncated}
              />

              <ChangeReport
                data={result.reconciliation}
              />

              {result.output_dataset_id && (
                <ExportButtons
                  datasetId={result.output_dataset_id}
                  onUseDataset={selectDataset}
                />
              )}

            </>
          )}

        </div>

      </div>

    </div>
  )
}

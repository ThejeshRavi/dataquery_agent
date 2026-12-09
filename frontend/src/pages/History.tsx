
import { useEffect, useState } from 'react'

import {
  getHistory,
  getOperationDetails,
  getErrorMessage,
} from '../services/api'

import type {
  HistoryRecord,
  HistoryDetail,
} from '../types'

import ReconciliationCard from '../components/ReconciliationCard'
import VerificationReport from '../components/VerificationReport'
import ChangeReport from '../components/ChangeReport'
import ExportButtons from '../components/ExportButtons'

export default function History() {

  const [records, setRecords] = useState<HistoryRecord[]>([])
  const [selected, setSelected] = useState<HistoryDetail | null>(null)

  const [loading, setLoading] = useState(true)
  const [detailLoading, setDetailLoading] = useState(false)
  const [error, setError] = useState('')

  async function loadHistory() {

    setLoading(true)
    setError('')

    try {
      setRecords(await getHistory())
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setLoading(false)
    }

  }

  useEffect(() => {
  let active = true

  getHistory()
    .then(data => {
      if (active) {
        setRecords(data)
      }
    })
    .catch(err => {
      if (active) {
        setError(getErrorMessage(err))
      }
    })
    .finally(() => {
      if (active) {
        setLoading(false)
      }
    })

  return () => {
    active = false
  }
}, [])

  async function viewDetails(operationId: string) {

    setError('')
    setSelected(null)
    setDetailLoading(true)

    try {
      const result = await getOperationDetails(operationId)
      setSelected(result)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setDetailLoading(false)
    }

  }

  return (
    <div className="space-y-6">

      <div className="flex items-center justify-between gap-3">

        <div>
          <h1 className="text-3xl font-bold">
            Audit history
          </h1>

          <p className="mt-2 text-sm text-slate-500">
            Review persisted operations and dataset lineage.
          </p>
        </div>

        <button
          className="secondary-button"
          disabled={loading || detailLoading}
          onClick={() => void loadHistory()}
        >
          Refresh
        </button>

      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      <section className="panel overflow-x-auto">

        {loading ? (

          <p>Loading audit history...</p>

        ) : (

          <table>

            <thead>
              <tr>
                <th>Operation</th>
                <th>Request</th>
                <th>Initial</th>
                <th>Output</th>
                <th>Modified</th>
                <th>Created</th>
                <th>Details</th>
              </tr>
            </thead>

            <tbody>

              {records.map(record => (
                <tr key={record.operation_id}>

                  <td>{record.operation_type}</td>

                  <td className="max-w-64 whitespace-normal">
                    {record.user_message || 'Direct operation'}
                  </td>

                  <td>{record.initial_record_count}</td>
                  <td>{record.output_record_count}</td>
                  <td>{record.modified_record_count}</td>

                  <td>{record.created_at}</td>

                  <td>

                    <button
                      className="secondary-button text-xs"
                      disabled={detailLoading}
                      onClick={() =>
                        void viewDetails(record.operation_id)
                      }
                    >
                      View
                    </button>

                  </td>

                </tr>
              ))}

              {records.length === 0 && (
                <tr>
                  <td
                    colSpan={7}
                    className="py-8 text-center text-slate-500"
                  >
                    No persisted operations found.
                  </td>
                </tr>
              )}

            </tbody>

          </table>

        )}

      </section>

      {detailLoading && (
        <div className="panel">
          Loading operation details...
        </div>
      )}

      {selected && (
        <>

          <section className="panel space-y-3">

            <h2 className="text-lg font-semibold">
              Operation details
            </h2>

            <p className="break-all text-sm">
              Operation ID: {selected.operation_id}
            </p>

            <p className="break-all text-sm">
              Source dataset: {selected.source_dataset_id}
            </p>

            {selected.lookup_dataset_id && (
              <p className="break-all text-sm">
                Lookup dataset: {selected.lookup_dataset_id}
              </p>
            )}

            <p className="break-all text-sm">
              Output dataset: {selected.output_dataset_id}
            </p>

            <details>

              <summary className="cursor-pointer text-sm">
                View stored operation plan
              </summary>

              <pre className="mt-3 overflow-auto rounded-lg
                              bg-slate-900 p-4 text-xs text-white">
                {JSON.stringify(
                  selected.operation_plan,
                  null,
                  2
                )}
              </pre>

            </details>

          </section>

          <ReconciliationCard
            data={selected.reconciliation_report}
          />

          <VerificationReport
            data={selected.verification_report}
          />

          <ChangeReport
            data={selected.reconciliation_report}
          />

          <ExportButtons
            datasetId={selected.output_dataset_id}
          />

        </>
      )}

    </div>
  )
}

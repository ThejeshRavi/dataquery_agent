
import { useState } from 'react'

import type { DataRecord } from '../types'

interface Props {
  columns: string[]
  records: DataRecord[]
  truncated?: boolean
}

const PAGE_SIZE = 10

function formatValue(value: unknown): string {
  if (value === null || value === undefined) {
    return 'NULL'
  }

  if (typeof value === 'object') {
    return JSON.stringify(value)
  }

  return String(value)
}

export default function DataTable({
  columns,
  records,
  truncated,
}: Props) {

  const [page, setPage] = useState(1)

  const totalPages = Math.max(
    1,
    Math.ceil(records.length / PAGE_SIZE)
  )

  const currentPage = Math.min(page, totalPages)

  const start = (currentPage - 1) * PAGE_SIZE

  const visibleRecords = records.slice(
    start,
    start + PAGE_SIZE
  )

  return (
    <section className="panel">

      <div className="mb-4 flex items-center justify-between">

        <h2 className="text-lg font-semibold">
          Retrieved records
        </h2>

        <span className="text-sm text-slate-500">
          {records.length} preview records
        </span>

      </div>

      {truncated && (
        <p className="mb-3 text-sm text-amber-700">
          Preview is limited. Export the dataset
          to retrieve the complete result.
        </p>
      )}

      <div className="overflow-x-auto">

        <table>

          <thead>
            <tr>
              {columns.map(column => (
                <th key={column}>{column}</th>
              ))}
            </tr>
          </thead>

          <tbody>

            {visibleRecords.map((record, index) => (
              <tr key={start + index}>

                {columns.map(column => (
                  <td key={column}>
                    <span className={
                      record[column] == null
                        ? 'text-slate-400 italic'
                        : ''
                    }>
                      {formatValue(record[column])}
                    </span>
                  </td>
                ))}

              </tr>
            ))}

            {records.length === 0 && (
              <tr>
                <td
                  colSpan={Math.max(columns.length, 1)}
                  className="py-8 text-center text-slate-500"
                >
                  No matching records found.
                </td>
              </tr>
            )}

          </tbody>

        </table>

      </div>

      <div className="mt-4 flex items-center
                      justify-between gap-3">

        <button
          className="secondary-button"
          disabled={currentPage === 1}
          onClick={() => setPage(currentPage - 1)}
        >
          Previous
        </button>

        <span className="text-sm text-slate-500">
          Page {currentPage} of {totalPages}
        </span>

        <button
          className="secondary-button"
          disabled={currentPage === totalPages}
          onClick={() => setPage(currentPage + 1)}
        >
          Next
        </button>

      </div>

    </section>
  )
}

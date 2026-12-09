
import type { Reconciliation } from '../types'

import DataTable from './DataTable'

interface Props {
  data: Reconciliation
}

export default function ChangeReport({ data }: Props) {

  const records = data.changes.map(change => ({
    record_id: change.record_id,
    column: change.column,
    change_type: change.change_type,
    original_value: change.original_value,
    modified_value: change.modified_value,
  }))

  return (
    <section className="space-y-4">

      <div className="panel">

        <h2 className="text-lg font-semibold">
          Modification report
        </h2>

        <div className="mt-4 grid gap-4 sm:grid-cols-2">

          <div>
            <p className="text-sm text-slate-500">
              Modified records
            </p>

            <p className="text-2xl font-bold">
              {data.modified_record_count}
            </p>
          </div>

          <div>
            <p className="text-sm text-slate-500">
              Modified cells
            </p>

            <p className="text-2xl font-bold">
              {data.modified_cell_count}
            </p>
          </div>

        </div>

        {data.added_columns.length > 0 && (
          <p className="mt-4 text-sm">
            Added columns: {data.added_columns.join(', ')}
          </p>
        )}

        {data.removed_columns.length > 0 && (
          <p className="mt-2 text-sm">
            Removed columns: {data.removed_columns.join(', ')}
          </p>
        )}

        <details className="mt-4 text-sm">

          <summary className="cursor-pointer font-medium">
            View affected record IDs
          </summary>

          <div className="mt-3 space-y-2 break-all">

            <p>
              Modified: {
                data.modified_record_ids.join(', ') || 'None'
              }
            </p>

            <p>
              Excluded: {
                data.excluded_record_ids.join(', ') || 'None'
              }
            </p>

            <p>
              Added: {
                data.added_record_ids.join(', ') || 'None'
              }
            </p>

          </div>

        </details>

      </div>

      {records.length > 0 ? (

        <DataTable
          columns={[
            'record_id',
            'column',
            'change_type',
            'original_value',
            'modified_value',
          ]}
          records={records}
        />

      ) : (

        <div className="panel text-sm text-slate-500">
          No record values were modified.
        </div>

      )}

    </section>
  )
}

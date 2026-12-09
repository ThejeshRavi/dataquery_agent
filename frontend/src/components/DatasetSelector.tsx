
import type { Dataset } from '../types'

interface Props {
  datasets: Dataset[]
  selectedId: string
  lookupId: string
  onSelect: (id: string) => void
  onLookupSelect: (id: string) => void
  disabled?: boolean
}

export default function DatasetSelector({
  datasets,
  selectedId,
  lookupId,
  onSelect,
  onLookupSelect,
  disabled,
}: Props) {

  const selected = datasets.find(
    dataset => dataset.dataset_id === selectedId
  )

  return (
    <section className="panel space-y-4">

      <h2 className="text-lg font-semibold">
        Dataset configuration
      </h2>

      <div>
        <label
          htmlFor="source-dataset"
          className="mb-2 block text-sm font-medium"
        >
          Source dataset
        </label>

        <select
          id="source-dataset"
          className="field text-sm"
          value={selectedId}
          disabled={disabled}
          onChange={event => onSelect(event.target.value)}
        >
          <option value="">Select dataset</option>

          {datasets.map(dataset => (
            <option
              key={dataset.dataset_id}
              value={dataset.dataset_id}
            >
              {dataset.filename} — {dataset.total_rows} rows
            </option>
          ))}
        </select>
      </div>

      {selected && (
        <div className="rounded-lg bg-slate-50 p-3 text-sm">
          <p>Records: {selected.total_rows}</p>
          <p>Columns: {selected.total_columns}</p>

          <p className="mt-1 break-all text-xs text-slate-500">
            ID: {selected.dataset_id}
          </p>
        </div>
      )}

      <div>
        <label
          htmlFor="lookup-dataset"
          className="mb-2 block text-sm font-medium"
        >
          Lookup dataset (optional)
        </label>

        <select
          id="lookup-dataset"
          className="field text-sm"
          value={lookupId}
          disabled={disabled}
          onChange={event =>
            onLookupSelect(event.target.value)
          }
        >
          <option value="">No lookup dataset</option>

          {datasets
            .filter(dataset =>
              dataset.dataset_id !== selectedId
            )
            .map(dataset => (
              <option
                key={dataset.dataset_id}
                value={dataset.dataset_id}
              >
                {dataset.filename}
              </option>
            ))}
        </select>
      </div>

    </section>
  )
}

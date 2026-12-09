
import { useEffect, useState } from 'react'

import type {
  DatasetProfile as Profile,
} from '../types'

import {
  getDatasetProfile,
  getErrorMessage,
} from '../services/api'

interface Props {
  datasetId: string
}

export default function DatasetProfile({
  datasetId,
}: Props) {

  const [profile, setProfile] = useState<Profile | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {

    let active = true

    async function load() {
      setLoading(true)
      setProfile(null)
      setError('')

      try {
        const response = await getDatasetProfile(datasetId)

        if (active) {
          setProfile(response)
        }

      } catch (err) {
        if (active) {
          setError(getErrorMessage(err))
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    void load()

    return () => {
      active = false
    }

  }, [datasetId])

  if (loading) {
    return (
      <div className="panel text-sm text-slate-500">
        Analyzing dataset...
      </div>
    )
  }

  if (error) {
    return <div className="error-message">{error}</div>
  }

  if (!profile) return null

  const metrics = [
    {
      label: 'Records',
      value: profile.initial_record_count,
    },
    {
      label: 'Columns',
      value: profile.total_columns,
    },
    {
      label: 'Missing cells',
      value: profile.missing_cells,
    },
    {
      label: 'Duplicate records',
      value: profile.duplicate_records,
    },
    {
      label: 'Completeness',
      value: `${profile.completeness_percentage}%`,
    },
  ]

  return (
    <section className="panel space-y-4">

      <h2 className="text-lg font-semibold">
        Dataset quality profile
      </h2>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-5">

        {metrics.map(metric => (
          <div
            key={metric.label}
            className="rounded-lg bg-slate-50 p-3"
          >

            <p className="text-xs text-slate-500">
              {metric.label}
            </p>

            <p className="mt-2 text-xl font-semibold">
              {metric.value}
            </p>

          </div>
        ))}

      </div>

      <details>

        <summary className="cursor-pointer text-sm font-medium">
          View column-level profile
        </summary>

        <div className="mt-3 overflow-x-auto">

          <table>

            <thead>
              <tr>
                <th>Column</th>
                <th>Data type</th>
                <th>Missing</th>
                <th>Unique</th>
                <th>Completeness</th>
              </tr>
            </thead>

            <tbody>

              {profile.column_profiles.map(column => (
                <tr key={column.column_name}>

                  <td>{column.column_name}</td>
                  <td>{column.data_type}</td>
                  <td>{column.missing_values}</td>
                  <td>{column.unique_values}</td>
                  <td>{column.completeness_percentage}%</td>

                </tr>
              ))}

            </tbody>

          </table>

        </div>

      </details>

    </section>
  )
}


import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts'

import {
  Database,
  CheckCircle2,
  Filter,
  Pencil,
  PlusCircle,
  ShieldCheck,
} from 'lucide-react'

import type { Reconciliation } from '../types'

interface Props {
  data: Reconciliation
}

export default function ReconciliationCard({ data }: Props) {

  const metrics = [
    {
      label: 'Initial records',
      value: data.initial_record_count,
      icon: Database,
      color: 'text-slate-700',
    },
    {
      label: 'Output records',
      value: data.output_record_count,
      icon: CheckCircle2,
      color: 'text-blue-600',
    },
    {
      label: 'Excluded records',
      value: data.excluded_record_count,
      icon: Filter,
      color: 'text-orange-600',
    },
    {
      label: 'Modified records',
      value: data.modified_record_count,
      icon: Pencil,
      color: 'text-purple-600',
    },
    {
      label: 'Added records',
      value: data.added_record_count,
      icon: PlusCircle,
      color: 'text-green-600',
    },
    {
      label: 'Unchanged records',
      value: data.unchanged_record_count,
      icon: ShieldCheck,
      color: 'text-teal-600',
    },
  ]

  const chartData = [
    { name: 'Initial', count: data.initial_record_count },
    { name: 'Output', count: data.output_record_count },
    { name: 'Excluded', count: data.excluded_record_count },
    { name: 'Modified', count: data.modified_record_count },
  ]

  return (
    <section className="panel space-y-5">

      <div className="flex flex-wrap items-center
                      justify-between gap-2">

        <h2 className="text-lg font-semibold">
          Record reconciliation
        </h2>

        <span className={
          data.reconciliation_passed
            ? 'text-sm font-medium text-green-700'
            : 'text-sm font-medium text-red-700'
        }>
          {data.reconciliation_passed
            ? 'Reconciliation passed'
            : 'Reconciliation failed'}
        </span>

      </div>

      <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">

        {metrics.map(metric => (
          <div
            key={metric.label}
            className="rounded-xl border border-slate-200 p-4"
          >

            <metric.icon
              size={20}
              className={metric.color}
            />

            <p className="mt-2 text-xs text-slate-500">
              {metric.label}
            </p>

            <p className={`mt-1 text-3xl font-bold ${metric.color}`}>
              {metric.value.toLocaleString()}
            </p>

          </div>
        ))}

      </div>

      <div className="grid gap-3 sm:grid-cols-3 text-sm">

        <div className="rounded-lg bg-slate-50 p-3">
          Matched: {data.matched_record_count ?? 'N/A'}
        </div>

        <div className="rounded-lg bg-slate-50 p-3">
          Unmatched: {data.unmatched_record_count ?? 'N/A'}
        </div>

        <div className="rounded-lg bg-slate-50 p-3">
          Modified cells: {data.modified_cell_count}
        </div>

      </div>

      <div className="h-64 w-full">

        <ResponsiveContainer width="100%" height="100%">

          <BarChart data={chartData}>

            <CartesianGrid
              strokeDasharray="3 3"
              vertical={false}
            />

            <XAxis dataKey="name" />

            <YAxis allowDecimals={false} />

            <Tooltip />

            <Bar
              dataKey="count"
              name="Records"
              fill="#2563eb"
              radius={[5, 5, 0, 0]}
            />

          </BarChart>

        </ResponsiveContainer>

      </div>

      <div className="rounded-lg bg-slate-50 p-4 text-sm">

        <p className="font-medium">
          Record balance
        </p>

        <p className="mt-2">
          {data.initial_record_count}
          {' − '}
          {data.excluded_record_count}
          {' + '}
          {data.added_record_count}
          {' = '}
          {data.output_record_count}
        </p>

        <p className="mt-1 text-xs text-slate-500">
          Initial − Excluded + Added = Output
        </p>

      </div>

    </section>
  )
}

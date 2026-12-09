
import {
  CheckCircle2,
  XCircle,
  MinusCircle,
  ShieldCheck,
} from 'lucide-react'

import type { Verification } from '../types'

interface Props {
  data: Verification
}

export default function VerificationReport({ data }: Props) {

  const checks = [
    {
      label: 'Record count verification',
      value: data.record_count_verified,
    },
    {
      label: 'Record identity verification',
      value: data.record_ids_verified,
    },
    {
      label: 'Schema verification',
      value: data.schema_verified,
    },
    {
      label: 'Unauthorized modification check',
      value: data.unauthorized_changes_verified,
    },
    {
      label: 'Lookup value verification',
      value: data.lookup_values_verified,
    },
    {
      label: 'Source value preservation',
      value: data.source_values_verified,
    },
    {
      label: 'Transformation value verification',
      value: data.transformation_values_verified,
    },
  ].filter(check => check.value !== undefined)

  const passed =
    data.verification_passed ??
    (
      data.record_ids_verified === true &&
      data.lookup_values_verified === true
    )

  const partial =
    data.transformation_values_verified === null

  return (
    <section className="panel space-y-4">

      <div className="flex items-center gap-2">

        <ShieldCheck
          size={22}
          className="text-blue-600"
        />

        <h2 className="text-lg font-semibold">
          Independent verification
        </h2>

      </div>

      <div className={
        !passed
          ? 'error-message'
          : partial
            ? 'rounded-lg bg-amber-50 p-3 text-amber-800'
            : 'success-message'
      }>
        {!passed
          ? 'Verification failed'
          : partial
            ? 'Available checks passed. Transformation values are not independently verified.'
            : 'All reported verification checks passed.'}
      </div>

      {checks.map(check => (
        <div
          key={check.label}
          className="flex items-center justify-between
                     gap-3 border-b border-slate-100 pb-3"
        >

          <span className="text-sm">
            {check.label}
          </span>

          <div className="flex items-center gap-2 text-sm">

            {check.value === true ? (
              <>
                <CheckCircle2
                  size={17}
                  className="text-green-600"
                />
                Passed
              </>
            ) : check.value === false ? (
              <>
                <XCircle
                  size={17}
                  className="text-red-600"
                />
                Failed
              </>
            ) : (
              <>
                <MinusCircle
                  size={17}
                  className="text-amber-600"
                />
                Not verified
              </>
            )}

          </div>

        </div>
      ))}

    </section>
  )
}

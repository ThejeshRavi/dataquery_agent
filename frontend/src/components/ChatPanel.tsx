
import { useState } from 'react'

import {
  Send,
  Sparkles,
  LoaderCircle,
} from 'lucide-react'

interface Props {
  onAsk: (message: string) => Promise<void>
  loading: boolean
  disabled: boolean
}

const examples = [
  'Retrieve all records where region is East',
  'Retrieve records where revenue is greater than 8000',
  'Replace East with Northeast in the region column',
  'Retrieve records where quantity is between 10 and 20',
]

export default function ChatPanel({
  onAsk,
  loading,
  disabled,
}: Props) {

  const [message, setMessage] = useState('')

  async function submit() {
    const question = message.trim()

    if (!question || loading || disabled) return

    await onAsk(question)
  }

  return (
    <section className="panel space-y-4">

      <div className="flex items-center gap-2">

        <Sparkles className="text-blue-600" size={22} />

        <h2 className="text-lg font-semibold">
          Ask DataQuery AI
        </h2>

      </div>

      <p className="text-sm text-slate-500">
        Describe the records you want to retrieve,
        validate, transform or enrich.
      </p>

      <textarea
        className="field min-h-28 resize-y"
        placeholder="Retrieve East region records where revenue exceeds 8000..."
        value={message}
        maxLength={4000}
        disabled={loading || disabled}
        onChange={event => setMessage(event.target.value)}
        onKeyDown={event => {
          if (
            event.key === 'Enter' &&
            !event.shiftKey &&
            !event.nativeEvent.isComposing
          ) {
            event.preventDefault()
            void submit()
          }
        }}
      />

      <div className="flex justify-between">

        <span className="text-xs text-slate-500">
          {message.length}/4000
        </span>

        <button
          className="primary-button flex items-center gap-2"
          disabled={
            loading || disabled || !message.trim()
          }
          onClick={() => void submit()}
        >

          {loading ? (
            <LoaderCircle
              size={18}
              className="animate-spin"
            />
          ) : (
            <Send size={18} />
          )}

          {loading ? 'Processing...' : 'Execute request'}

        </button>

      </div>

      <div>

        <p className="mb-2 text-xs font-medium text-slate-500">
          EXAMPLE REQUESTS
        </p>

        <div className="flex flex-wrap gap-2">

          {examples.map(example => (
            <button
              key={example}
              disabled={loading || disabled}
              onClick={() => setMessage(example)}
              className="rounded-lg border border-slate-200
                         px-3 py-2 text-xs hover:bg-blue-50"
            >
              {example}
            </button>
          ))}

        </div>

      </div>

    </section>
  )
}

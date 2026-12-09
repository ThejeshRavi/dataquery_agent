
import { useEffect, useState } from 'react'

import type { ReactNode } from 'react'

import {
  Database,
  LayoutDashboard,
  History,
  Circle,
} from 'lucide-react'

import { checkHealth } from '../services/api'

interface Props {
  children: ReactNode
  page: 'workspace' | 'history'
  onNavigate: (page: 'workspace' | 'history') => void
}

export default function MainLayout({
  children,
  page,
  onNavigate,
}: Props) {

  const [health, setHealth] = useState<
    'checking' | 'online' | 'offline'
  >('checking')

  useEffect(() => {

    let active = true

    async function check() {
      try {

        const healthy = await checkHealth()

        if (active) {
          setHealth(healthy ? 'online' : 'offline')
        }

      } catch {

        if (active) {
          setHealth('offline')
        }

      }
    }

    void check()

    const interval = window.setInterval(check, 15000)

    return () => {
      active = false
      window.clearInterval(interval)
    }

  }, [])

  return (
    <div className="min-h-screen">

      <header className="flex flex-wrap items-center
                         justify-between gap-4 bg-slate-900
                         px-6 py-5 text-white">

        <div className="flex items-center gap-3">

          <Database
            size={30}
            className="text-blue-400"
          />

          <div>

            <h1 className="text-xl font-semibold">
              DataQuery AI
            </h1>

            <p className="text-xs text-slate-400">
              Intelligent Data Operations
            </p>

          </div>

        </div>

        <div className="flex items-center gap-2 text-sm">

          <Circle
            size={10}
            fill="currentColor"
            className={
              health === 'online'
                ? 'text-green-400'
                : health === 'offline'
                  ? 'text-red-400'
                  : 'text-amber-400'
            }
          />

          {health === 'online'
            ? 'Backend connected'
            : health === 'offline'
              ? 'Backend disconnected'
              : 'Checking connection'}

        </div>

      </header>

      <div className="flex min-h-[calc(100vh-80px)] flex-col md:flex-row">

        <aside className="w-full border-r border-slate-200
                          bg-white p-4 md:w-56 md:shrink-0">

          <p className="mb-4 px-2 text-xs font-semibold
                        tracking-wider text-slate-400">
            WORKSPACE
          </p>

          <nav className="flex gap-2 md:flex-col">

            <button
              onClick={() => onNavigate('workspace')}
              className={`flex items-center gap-3 rounded-lg
                          px-3 py-3 text-left text-sm ${
                page === 'workspace'
                  ? 'bg-blue-50 font-medium text-blue-700'
                  : 'text-slate-600 hover:bg-slate-50'
              }`}
            >

              <LayoutDashboard size={19} />

              Data workspace

            </button>

            <button
              onClick={() => onNavigate('history')}
              className={`flex items-center gap-3 rounded-lg
                          px-3 py-3 text-left text-sm ${
                page === 'history'
                  ? 'bg-blue-50 font-medium text-blue-700'
                  : 'text-slate-600 hover:bg-slate-50'
              }`}
            >

              <History size={19} />

              Audit history

            </button>

          </nav>

          <div className="mt-10 hidden border-t
                          border-slate-200 pt-5 md:block">

            <p className="text-xs font-medium text-slate-500">
              TECHNOLOGY STACK
            </p>

            <div className="mt-3 space-y-2 text-xs text-slate-500">
              <p>React + TypeScript</p>
              <p>FastAPI + Python</p>
              <p>LangGraph + Groq</p>
              <p>DuckDB + Pandas</p>
            </div>

          </div>

        </aside>

        <main className="min-w-0 flex-1 p-4 lg:p-8">

          {children}

        </main>

      </div>

    </div>
  )
}

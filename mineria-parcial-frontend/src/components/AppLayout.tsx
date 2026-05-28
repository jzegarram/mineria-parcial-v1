import { ReactNode } from "react"
import { Link, useLocation } from "react-router-dom"
import { BarChart3, Database, History, Lightbulb, Settings2, Menu } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { formatNumber } from "@/utils/formatting"
import { useState } from "react"

interface AppLayoutProps {
  children: ReactNode
  datasetInfo?: {
    filename?: string
    datasetId?: string
    rows?: number
    columns?: number
  }
}

const navItems = [
  { path: "/datasets", label: "Datasets", icon: Database, gradient: "from-blue-500 to-cyan-500" },
  { path: "/analysis", label: "Análisis", icon: Settings2, gradient: "from-purple-500 to-pink-500" },
  { path: "/history", label: "Historial", icon: History, gradient: "from-orange-500 to-red-500" },
  { path: "/techniques", label: "Técnicas", icon: Lightbulb, gradient: "from-emerald-500 to-teal-500" },
]

export function AppLayout({ children, datasetInfo }: AppLayoutProps) {
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex flex-col lg:flex-row">
      {/* Sidebar */}
      <aside
        className={`w-72 overflow-y-auto border-r border-slate-700/50 bg-gradient-to-b from-slate-800 to-slate-900 backdrop-blur-xl transition-all duration-300 flex-shrink-0 ${
          sidebarOpen ? "block" : "hidden"
        } lg:block`}
      >
        <div className="flex h-full flex-col gap-6 p-6">
          {/* Logo/Brand */}
          <Link
            to="/analysis"
            className="group flex items-center gap-3 rounded-xl p-3 transition hover:bg-white/10"
          >
            <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 via-purple-500 to-pink-500 text-white shadow-xl group-hover:shadow-2xl transition">
              <BarChart3 className="h-6 w-6" />
            </div>
            <div className="min-w-0">
              <div className="text-sm font-bold text-white">Feature Mining</div>
              <div className="text-xs text-slate-400">v1.0</div>
            </div>
          </Link>

          <div className="h-px bg-gradient-to-r from-slate-700/30 via-slate-600/50 to-slate-700/30" />

          {/* Navigation */}
          <nav className="space-y-2">
            <div className="px-3 text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
              Herramientas
            </div>
            {navItems.map((item) => {
              const Icon = item.icon
              const isActive = location.pathname === item.path
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setSidebarOpen(false)}
                  className={`group flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition ${
                    isActive
                      ? `bg-gradient-to-r ${item.gradient} text-white shadow-lg shadow-${item.gradient.split(' ')[1]}/50`
                      : "text-slate-300 hover:bg-white/10"
                  }`}
                >
                  <div
                    className={`flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br ${item.gradient} text-white group-hover:shadow-lg transition ${
                      isActive ? "shadow-xl" : ""
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                  </div>
                  <span className="flex-1">{item.label}</span>
                </Link>
              )
            })}
          </nav>

          {/* Dataset Info Card */}
          {datasetInfo?.datasetId && (
            <>
              <div className="h-px bg-gradient-to-r from-slate-700/30 via-slate-600/50 to-slate-700/30" />
              <div className="space-y-3">
                <div className="px-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
                  Dataset Activo
                </div>
                <div className="rounded-xl bg-gradient-to-br from-slate-700/50 to-slate-800/50 p-4 border border-slate-600/30 backdrop-blur-sm">
                  <div className="mb-3 truncate text-sm font-semibold text-white">
                    {datasetInfo.filename ?? "Sin nombre"}
                  </div>
                  <div className="space-y-2 text-xs">
                    <div className="flex items-center justify-between">
                      <span className="text-slate-400">ID:</span>
                      <span className="font-mono font-medium text-slate-200 max-w-32 truncate">
                        {datasetInfo.datasetId}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-slate-400">Filas:</span>
                      <span className="font-medium text-slate-200">
                        {formatNumber(datasetInfo.rows)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-slate-400">Columnas:</span>
                      <span className="font-medium text-slate-200">
                        {formatNumber(datasetInfo.columns)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </>
          )}

          {/* Footer */}
          <div className="mt-auto space-y-3 border-t border-slate-700/30 pt-4">
            <p className="text-xs leading-5 text-slate-400">
              Análisis exploratorio y selección de variables con técnicas de ML.
            </p>
            <div className="flex gap-2 text-xs">
              <span className="inline-block rounded-full bg-gradient-to-r from-blue-500/20 to-purple-500/20 px-3 py-1 text-blue-300 font-medium border border-blue-500/30">
                v1.0
              </span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Mobile Menu Button */}
        <div className="sticky top-0 z-30 px-4 py-3 lg:hidden">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="rounded-lg p-2 hover:bg-slate-700/50 transition"
          >
            <Menu className="h-5 w-5 text-slate-300" />
          </button>
        </div>

        {/* Content */}
        <main className="flex-1 space-y-6 p-4 sm:p-6 lg:p-8 overflow-y-auto">
          {children}
        </main>
      </div>

      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div
          className="absolute inset-0 z-20 bg-black/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
    </div>
  )
}

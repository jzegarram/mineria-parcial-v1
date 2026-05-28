import { useState } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { ChevronDown } from "lucide-react"
import { type Dataset } from "@/services/api"

interface ColumnStat {
  name: string
  type: "numerical" | "categorical"
  missing: number
  unique?: number
  mean?: number
  std?: number
  min?: number
  max?: number
  mostCommon?: string
}

interface DatasetPreviewProps {
  dataset: Dataset
  stats: {
    total_rows: number
    total_columns: number
    numerical_columns: string[]
    categorical_columns: string[]
    missing_values: Record<string, number>
    column_stats: Record<string, unknown>
  } | null
}

export function DatasetPreview({ dataset, stats }: DatasetPreviewProps) {
  const [expandedSection, setExpandedSection] = useState<string | null>("dimensions")

  const dimensions = {
    rows: dataset.total_rows,
    columns: dataset.total_columns,
    size: dataset.memory_usage_mb,
  }

  const numericalCols = stats?.numerical_columns || []
  const categoricalCols = stats?.categorical_columns || []

  const sections = [
    {
      id: "dimensions",
      title: "Dimensiones del Dataset",
      icon: "📊",
      content: (
        <div className="grid grid-cols-3 gap-4">
          <div className="rounded-lg bg-slate-700/50 p-4">
            <p className="text-xs text-slate-400 uppercase">Filas</p>
            <p className="mt-2 text-2xl font-bold text-white">{dimensions.rows.toLocaleString()}</p>
          </div>
          <div className="rounded-lg bg-slate-700/50 p-4">
            <p className="text-xs text-slate-400 uppercase">Columnas</p>
            <p className="mt-2 text-2xl font-bold text-white">{dimensions.columns}</p>
          </div>
          <div className="rounded-lg bg-slate-700/50 p-4">
            <p className="text-xs text-slate-400 uppercase">Tamaño</p>
            <p className="mt-2 text-2xl font-bold text-white">{dimensions.size.toFixed(2)} MB</p>
          </div>
        </div>
      ),
    },
    {
      id: "columns",
      title: "Tipos de Columnas",
      icon: "📋",
      content: (
        <div className="space-y-3">
          {numericalCols.length > 0 && (
            <div>
              <p className="text-sm font-semibold text-cyan-300 mb-2">
                Numéricas ({numericalCols.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {numericalCols.map((col) => (
                  <span
                    key={col}
                    className="inline-block px-3 py-1 rounded-full bg-cyan-900/30 text-cyan-300 border border-cyan-700/50 text-xs font-medium"
                  >
                    {col}
                  </span>
                ))}
              </div>
            </div>
          )}
          {categoricalCols.length > 0 && (
            <div>
              <p className="text-sm font-semibold text-orange-300 mb-2">
                Categóricas ({categoricalCols.length})
              </p>
              <div className="flex flex-wrap gap-2">
                {categoricalCols.map((col) => (
                  <span
                    key={col}
                    className="inline-block px-3 py-1 rounded-full bg-orange-900/30 text-orange-300 border border-orange-700/50 text-xs font-medium"
                  >
                    {col}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      ),
    },
    {
      id: "missing",
      title: "Valores Faltantes",
      icon: "⚠️",
      content: (
        <div className="space-y-2">
          {stats?.missing_values && Object.keys(stats.missing_values).length > 0 ? (
            Object.entries(stats.missing_values).map(([col, count]) => {
              const percentage = ((count / dataset.total_rows) * 100).toFixed(2)
              return (
                <div key={col} className="flex items-center justify-between rounded-lg bg-slate-700/30 p-3">
                  <span className="text-sm font-medium text-white">{col}</span>
                  <div className="text-right">
                    <p className="text-xs text-slate-400">{count} valores</p>
                    <div className="mt-1 h-1.5 w-24 rounded-full bg-slate-700">
                      <div
                        className={`h-full rounded-full transition ${
                          parseFloat(percentage) > 20
                            ? "bg-rose-500"
                            : parseFloat(percentage) > 5
                              ? "bg-amber-500"
                              : "bg-emerald-500"
                        }`}
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                    <p className="mt-1 text-xs text-slate-400">{percentage}%</p>
                  </div>
                </div>
              )
            })
          ) : (
            <p className="text-sm text-slate-400">Sin valores faltantes</p>
          )}
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-3">
      {sections.map((section) => (
        <Card key={section.id} className="border-slate-700 bg-slate-800/50">
          <button
            onClick={() =>
              setExpandedSection(
                expandedSection === section.id ? null : section.id
              )
            }
            className="w-full"
          >
            <CardContent className="p-4 sm:p-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="text-xl">{section.icon}</span>
                  <h4 className="text-sm font-semibold text-white">{section.title}</h4>
                </div>
                <ChevronDown
                  className={`h-5 w-5 text-slate-400 transition ${
                    expandedSection === section.id ? "rotate-180" : ""
                  }`}
                />
              </div>

              {expandedSection === section.id && (
                <div className="mt-4 pt-4 border-t border-slate-700">
                  {section.content}
                </div>
              )}
            </CardContent>
          </button>
        </Card>
      ))}
    </div>
  )
}

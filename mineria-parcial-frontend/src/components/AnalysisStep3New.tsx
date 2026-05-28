import { useEffect, useState } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { FeatureRankingTable } from "@/components/FeatureRankingTable"
import { apiClient, type NormalizedResponse } from "@/services/api"
import { Download, ArrowLeft } from "lucide-react"
import type { AnalysisConfig } from "./AnalysisStep2"

interface AnalysisStep3Props {
  config: AnalysisConfig
  onReset: () => void
  onBack: () => void
}

interface ErrorResponse {
  status: number
  detail: string
  code: string
  suggestion?: string
}

export function AnalysisStep3({ config, onReset, onBack }: AnalysisStep3Props) {
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ErrorResponse | null>(null)
  const [result, setResult] = useState<NormalizedResponse | null>(null)

  useEffect(() => {
    const executeAnalysis = async () => {
      try {
        setLoading(true)
        setError(null)

        const formData = new FormData()
        formData.append("file", config.file)
        formData.append("target_column", config.target_column)
        formData.append("technique", config.technique)
        formData.append("k", String(config.k))
        formData.append("task_type", config.task_type)

        const response = await apiClient.analyzeFeaturesNormalized(formData)
        setResult(response)
      } catch (err: any) {
        setError(err)
      } finally {
        setLoading(false)
      }
    }

    executeAnalysis()
  }, [config])

  const handleExportFile = async (type: "dataset" | "importance" | "summary") => {
    if (!result) return

    try {
      const formData = new FormData()
      formData.append("file", config.file)
      formData.append("target_column", config.target_column)
      formData.append("technique", config.technique)
      formData.append("k", String(config.k))
      formData.append("task_type", config.task_type)

      let filename = ""
      let contentType = ""

      if (type === "dataset") {
        const blob = await apiClient.exportReducedDataset(formData, "csv")
        filename = `dataset_reducido_${config.technique}_${new Date().toISOString().split("T")[0]}.csv`
        contentType = "text/csv"
        downloadBlob(blob, filename)
      } else if (type === "importance") {
        const blob = await apiClient.exportFeatureImportance(formData, "csv")
        filename = `ranking_features_${config.technique}_${new Date().toISOString().split("T")[0]}.csv`
        contentType = "text/csv"
        downloadBlob(blob, filename)
      } else if (type === "summary") {
        const summary = await apiClient.exportAnalysisSummary(formData)
        const jsonStr = JSON.stringify(summary, null, 2)
        const blob = new Blob([jsonStr], { type: "application/json" })
        filename = `reporte_analisis_${config.technique}_${new Date().toISOString().split("T")[0]}.json`
        downloadBlob(blob, filename)
      }
    } catch (err) {
      console.error("Export error:", err)
    }
  }

  const downloadBlob = (blob: Blob, filename: string) => {
    const url = URL.createObjectURL(blob)
    const a = document.createElement("a")
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  if (loading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block">
          <div className="h-8 w-8 border-4 border-slate-600 border-t-blue-500 rounded-full animate-spin" />
        </div>
        <p className="text-slate-400 mt-4">Ejecutando análisis...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="space-y-6">
        <Card className="border-rose-700/50 bg-rose-900/10">
          <CardContent className="p-6">
            <p className="text-sm font-semibold text-rose-300 mb-2">Error en la ejecución</p>
            <p className="text-sm text-rose-300 mb-3">{error.detail}</p>
            {error.suggestion && (
              <div className="mt-3 p-3 rounded bg-slate-700/30 border border-slate-600">
                <p className="text-xs font-semibold text-slate-300 mb-1">Sugerencia:</p>
                <p className="text-xs text-slate-300">{error.suggestion}</p>
              </div>
            )}
          </CardContent>
        </Card>
        <div className="flex gap-3">
          <Button
            onClick={onBack}
            className="flex-1 bg-slate-700 hover:bg-slate-600 text-white font-semibold flex items-center justify-center gap-2"
          >
            <ArrowLeft className="h-4 w-4" />
            Volver a Configuración
          </Button>
        </div>
      </div>
    )
  }

  if (!result) return null

  const { data } = result

  return (
    <div className="space-y-6">
      {/* Summary Card */}
      <Card className="border-blue-700/50 bg-blue-900/20">
        <CardContent className="p-6">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase">Técnica</p>
              <p className="font-semibold text-white mt-1">{data.method}</p>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase">Score Type</p>
              <p className="font-semibold text-white mt-1">{data.score_type}</p>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase">Tarea</p>
              <p className="font-semibold text-white mt-1">{data.task_type}</p>
            </div>
            <div>
              <p className="text-xs font-semibold text-slate-400 uppercase">Tiempo</p>
              <p className="font-semibold text-white mt-1">{data.metadata.execution_time_ms.toFixed(1)}ms</p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Warnings */}
      {data.metadata.warnings.length > 0 && (
        <Card className="border-amber-700/50 bg-amber-900/10">
          <CardContent className="p-4">
            <p className="text-xs font-semibold text-amber-300 mb-2 uppercase">Advertencias</p>
            <ul className="space-y-1">
              {data.metadata.warnings.map((warning, i) => (
                <li key={i} className="text-sm text-amber-300">
                  • {warning}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}

      {/* Selected Features */}
      <Card className="border-emerald-700/50 bg-emerald-900/10">
        <CardContent className="p-6 space-y-4">
          <h4 className="text-lg font-bold text-white">Features Seleccionadas</h4>
          <div className="grid gap-2">
            {data.selected_features.map((feature, index) => (
              <div
                key={feature}
                className="flex items-center gap-3 rounded-lg bg-emerald-900/20 px-4 py-3 border border-emerald-700/50"
              >
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-emerald-600 text-sm font-bold text-white">
                  {index + 1}
                </span>
                <span className="font-semibold text-white">{feature}</span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Feature Ranking Table */}
      <Card className="border-slate-700 bg-slate-800/50">
        <CardContent className="p-6 space-y-4">
          <h4 className="text-lg font-bold text-white">Ranking Completo</h4>
          <FeatureRankingTable ranking={data.ranking} scoreType={data.score_type} />
        </CardContent>
      </Card>

      {/* Export Options */}
      <div className="space-y-4">
        <h4 className="text-sm font-semibold text-slate-300 uppercase tracking-wide">Exportar Resultados</h4>

        <div className="grid gap-3 sm:grid-cols-3">
          {/* Reduced Dataset */}
          <Card className="border-slate-700 bg-slate-800/50">
            <CardContent className="p-4 space-y-3">
              <h5 className="text-sm font-semibold text-white">Dataset Reducido</h5>
              <p className="text-xs text-slate-400">
                Descarga el dataset con solo las características seleccionadas
              </p>
              <Button
                onClick={() => handleExportFile("dataset")}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm flex items-center justify-center gap-2"
              >
                <Download className="h-4 w-4" />
                CSV
              </Button>
            </CardContent>
          </Card>

          {/* Feature Importance Ranking */}
          <Card className="border-slate-700 bg-slate-800/50">
            <CardContent className="p-4 space-y-3">
              <h5 className="text-sm font-semibold text-white">Ranking de Features</h5>
              <p className="text-xs text-slate-400">
                Descarga la tabla con scores raw y normalizados
              </p>
              <Button
                onClick={() => handleExportFile("importance")}
                className="w-full bg-purple-600 hover:bg-purple-700 text-white font-semibold text-sm flex items-center justify-center gap-2"
              >
                <Download className="h-4 w-4" />
                CSV
              </Button>
            </CardContent>
          </Card>

          {/* Analysis Summary */}
          <Card className="border-slate-700 bg-slate-800/50">
            <CardContent className="p-4 space-y-3">
              <h5 className="text-sm font-semibold text-white">Reporte Completo</h5>
              <p className="text-xs text-slate-400">
                Descarga el reporte JSON con toda la información
              </p>
              <Button
                onClick={() => handleExportFile("summary")}
                className="w-full bg-cyan-600 hover:bg-cyan-700 text-white font-semibold text-sm flex items-center justify-center gap-2"
              >
                <Download className="h-4 w-4" />
                JSON
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        <Button
          onClick={onBack}
          className="flex-1 bg-slate-700 hover:bg-slate-600 text-white font-semibold flex items-center justify-center gap-2"
        >
          <ArrowLeft className="h-4 w-4" />
          Atrás
        </Button>
        <Button
          onClick={onReset}
          className="flex-1 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-700 hover:to-cyan-700 text-white font-semibold"
        >
          Nuevo Análisis
        </Button>
      </div>
    </div>
  )
}

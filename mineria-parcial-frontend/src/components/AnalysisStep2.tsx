import { useState, useEffect } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Tooltip } from "@/components/Tooltip"
import { useFeatureTechniques } from "@/hooks/useFeatureTechniques"
import { ArrowLeft } from "lucide-react"
import type { TechniqueNew } from "@/services/api"

export interface AnalysisConfig {
  file: File
  datasetName: string
  target_column: string
  technique: string
  k: number
  task_type: "regression" | "classification"
}

interface AnalysisStep2Props {
  file: File | null
  headers: string[]
  onConfigured: (config: AnalysisConfig) => void
  onBack: () => void
}

function detectColumnType(values: string[]): "numerical" | "categorical" {
  let numericalCount = 0
  const sample = values.slice(0, 20)

  for (const val of sample) {
    if (!val || val.trim() === "") continue
    const trimmed = val.trim()
    if (!isNaN(Number(trimmed))) {
      numericalCount++
    }
  }

  return numericalCount / Math.max(1, sample.length) > 0.7 ? "numerical" : "categorical"
}

function inferTaskType(columnType: "numerical" | "categorical"): "regression" | "classification" {
  return columnType === "numerical" ? "regression" : "classification"
}

function detectInputType(columnTypes: Record<string, "numerical" | "categorical">, excludeColumn?: string): "numerical" | "categorical" | "mixed" {
  const types = Object.entries(columnTypes)
    .filter(([col]) => col !== excludeColumn)
    .map(([, type]) => type)

  if (types.length === 0) return "numerical"

  const numericalCount = types.filter((t) => t === "numerical").length
  const categoricalCount = types.filter((t) => t === "categorical").length

  if (numericalCount === 0) return "categorical"
  if (categoricalCount === 0) return "numerical"
  return "mixed"
}

export function AnalysisStep2({ file, headers, onConfigured, onBack }: AnalysisStep2Props) {
  const { techniques, loading: techniquesLoading } = useFeatureTechniques()
  const [config, setConfig] = useState<Partial<AnalysisConfig>>({
    k: 3,
    task_type: undefined,
  })
  const [csvPreview, setCsvPreview] = useState<string[][]>([])
  const [columnTypes, setColumnTypes] = useState<Record<string, "numerical" | "categorical">>({})
  const [inputType, setInputType] = useState<"numerical" | "categorical" | "mixed" | null>(null)
  const [targetType, setTargetType] = useState<"numerical" | "categorical" | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (file) {
      const loadPreview = async () => {
        try {
          const text = await file.text()
          const lines = text.split("\n").filter((l) => l.trim())

          // Preview (primeras 6 líneas)
          const previewLines = lines.slice(0, 6)
          const parsed = previewLines.map((line) => line.split(",").map((c) => c.trim()))
          setCsvPreview(parsed)

          // Detectar tipos usando TODAS las líneas de datos
          const types: Record<string, "numerical" | "categorical"> = {}
          const headerRow = lines[0]?.split(",").map((c) => c.trim()) || []

          if (headerRow.length > 0 && lines.length > 1) {
            for (let colIdx = 0; colIdx < headerRow.length; colIdx++) {
              const colName = headerRow[colIdx]
              // Usar TODOS los datos, no solo los primeros 6
              const values = lines.slice(1).map((line) => {
                const cells = line.split(",")
                return cells[colIdx]?.trim() || ""
              })
              types[colName] = detectColumnType(values)
            }
          }

          setColumnTypes(types)
        } catch (err) {
          console.error("Error loading preview:", err)
          setError("Error al cargar preview")
        }
      }
      loadPreview()
    }
  }, [file])

  const filteredTechniques = techniques.filter((tech) => {
    if (!config.task_type || !tech.compatible_task_types) return false
    if (!tech.compatible_task_types.includes(config.task_type)) return false

    // Si no hemos detectado tipos aún, mostrar todas las técnicas del task_type
    if (!config.target_column) return true

    // Verificar compatibilidad con target_type
    if (targetType && tech.compatible_target_types?.length) {
      if (!tech.compatible_target_types.includes(targetType)) {
        console.warn(`Filtrando ${tech.id}: espera target ${tech.compatible_target_types}, tenemos ${targetType}`)
        return false
      }
    }

    // Verificar compatibilidad con input_type
    if (inputType && tech.compatible_input_types?.length) {
      if (!tech.compatible_input_types.includes(inputType) && !tech.compatible_input_types.includes("mixed")) {
        console.warn(`Filtrando ${tech.id}: espera input ${tech.compatible_input_types}, tenemos ${inputType}`)
        return false
      }
    }

    return true
  })

  const selectedTechnique = techniques.find((t) => t.id === config.technique)
  const isComplete =
    file &&
    config.task_type &&
    config.target_column &&
    config.technique &&
    config.k &&
    config.k > 0 &&
    config.k <= headers.length - 1

  const handleContinue = () => {
    if (!file || !isComplete) return
    onConfigured({
      file,
      datasetName: file.name,
      target_column: config.target_column!,
      technique: config.technique!,
      k: config.k!,
      task_type: config.task_type!,
    })
  }


  return (
    <div className="space-y-6">
      {/* CSV Preview */}
      {csvPreview.length > 0 && (
        <Card className="border-slate-700 bg-slate-800/50">
          <CardContent className="p-6 space-y-4">
            <h4 className="text-sm font-semibold text-slate-300">Vista Previa del CSV</h4>
            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-900">
                    {csvPreview[0]?.map((header, i) => (
                      <th key={i} className="px-3 py-2 text-left text-slate-300 font-semibold border border-slate-700">
                        {header}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {csvPreview.slice(1, 4).map((row, i) => (
                    <tr key={i} className="hover:bg-slate-700/30 border-b border-slate-700">
                      {row.map((cell, j) => (
                        <td key={j} className="px-3 py-2 text-slate-400 border border-slate-700 truncate max-w-xs">
                          {cell || "-"}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Target Column Selection */}
      <Card className="border-slate-700 bg-slate-800/50">
        <CardContent className="p-6 space-y-4">
          <div className="flex items-center gap-2">
            <label className="block text-sm font-semibold text-white">
              Variable Objetivo
            </label>
            <Tooltip content="Selecciona la variable que deseas predecir. El tipo se detectará automáticamente." />
          </div>
          <select
            value={config.target_column || ""}
            onChange={(e) => {
              const selected = e.target.value
              const columnType = columnTypes[selected]
              const inferred = columnType ? inferTaskType(columnType) : undefined
              const detectedInput = detectInputType(columnTypes, selected)
              setConfig({
                ...config,
                target_column: selected,
                task_type: inferred,
                technique: undefined,
              })
              setInputType(detectedInput)
              setTargetType(columnType || null)
            }}
            className="w-full px-4 py-2 rounded-lg bg-slate-700/50 border border-slate-600 text-white text-sm font-medium hover:bg-slate-700 transition focus:outline-none focus:ring-2 focus:ring-blue-500 cursor-pointer"
          >
            <option value="">-- Selecciona variable objetivo --</option>
            {headers.map((header) => (
              <option key={header} value={header}>
                {header}
                {columnTypes[header] && ` (${columnTypes[header] === "numerical" ? "Numérica" : "Categórica"})`}
              </option>
            ))}
          </select>
        </CardContent>
      </Card>

      {config.target_column && config.task_type && (
        <>
          <Card className="border-blue-700/50 bg-blue-900/10">
            <CardContent className="p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold text-slate-400 uppercase">Tipo de Tarea Detectado</p>
                  <p className="text-sm font-semibold text-blue-300 mt-1">
                    {config.task_type === "regression" ? "Regresión" : "Clasificación"}
                  </p>
                </div>
                <div className="text-xs text-slate-400">
                  Target: <span className="font-semibold text-slate-300">{columnTypes[config.target_column] === "numerical" ? "Numérica" : "Categórica"}</span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Debug Info */}
          <Card className="border-slate-700 bg-slate-800/30">
            <CardContent className="p-3">
              <p className="text-xs text-slate-400">
                <strong>Debug:</strong> inputType={inputType}, targetType={targetType}, técnicas disponibles={filteredTechniques.length}/{techniques.length}
              </p>
            </CardContent>
          </Card>
        </>
      )}

      {config.task_type && (
        <>

          {/* Number of Features */}
          <Card className="border-slate-700 bg-slate-800/50">
            <CardContent className="p-6 space-y-4">
              <div className="flex items-center gap-2">
                <label className="block text-sm font-semibold text-white">
                  Número de Características a Seleccionar
                </label>
                <Tooltip content={`Rango: 1 a ${Math.max(1, headers.length - 1)}`} />
              </div>
              <div className="flex gap-3">
                <input
                  type="number"
                  min="1"
                  max={headers.length - 1}
                  value={config.k || ""}
                  onChange={(e) =>
                    setConfig({ ...config, k: parseInt(e.target.value) || 1 })
                  }
                  className="flex-1 px-4 py-2 rounded-lg bg-slate-700/50 border border-slate-600 text-white text-sm font-medium focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <span className="text-sm text-slate-400 py-2">
                  de {headers.length - 1}
                </span>
              </div>
            </CardContent>
          </Card>

          {/* Technique Selection */}
          <Card className="border-slate-700 bg-slate-800/50">
            <CardContent className="p-6 space-y-4">
              <label className="block text-sm font-semibold text-white">
                Selecciona Técnica
              </label>

              {techniquesLoading ? (
                <p className="text-sm text-slate-400">Cargando técnicas...</p>
              ) : (
                <div className="space-y-2 max-h-96 overflow-y-auto">
                  {filteredTechniques.map((tech) => (
                    <button
                      key={tech.id}
                      onClick={() => setConfig({ ...config, technique: tech.id })}
                      className={`w-full rounded-lg p-3 text-left transition border-2 ${
                        config.technique === tech.id
                          ? "border-blue-600 bg-blue-900/30"
                          : "border-slate-700 bg-slate-700/30 hover:border-slate-600"
                      }`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="min-w-0 flex-1">
                          <p className="font-semibold text-white">{tech.name}</p>
                          <p className="text-xs text-slate-400 mt-1">{tech.description}</p>
                          <div className="flex gap-2 mt-2 flex-wrap">
                            <span className="inline-block text-xs bg-slate-700/50 text-slate-300 px-2 py-1 rounded">
                              {tech.category}
                            </span>
                            <span className="inline-block text-xs bg-slate-700/50 text-slate-300 px-2 py-1 rounded">
                              {tech.score_type}
                            </span>
                          </div>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              )}

              {config.technique && selectedTechnique && (
                <div className="mt-4 p-3 rounded-lg bg-slate-700/30 border border-slate-600">
                  <p className="text-xs font-semibold text-slate-300 mb-2">Información de la Técnica</p>
                  <div className="grid grid-cols-2 gap-2 text-xs text-slate-400">
                    <div>
                      <p className="font-semibold">Complejidad</p>
                      <p>{selectedTechnique.computational_complexity}</p>
                    </div>
                    <div>
                      <p className="font-semibold">Score Type</p>
                      <p>{selectedTechnique.score_type}</p>
                    </div>
                    <div className="col-span-2">
                      <p className="font-semibold">Ideal para</p>
                      <p>{selectedTechnique.best_for}</p>
                    </div>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </>
      )}

      {error && (
        <Card className="border-rose-700/50 bg-rose-900/10">
          <CardContent className="p-4">
            <p className="text-sm text-rose-300">{error}</p>
          </CardContent>
        </Card>
      )}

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
          onClick={handleContinue}
          disabled={!isComplete}
          className="flex-1 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-700 hover:to-cyan-700 text-white font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Ejecutar Análisis
        </Button>
      </div>
    </div>
  )
}

import { useState } from "react"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Upload, File, Download } from "lucide-react"
import { useDatasets } from "@/hooks/useDatasets"
import { apiClient } from "@/services/api"

interface AnalysisStep1Props {
  onFileReady: (file: File, headers: string[], datasetName: string) => void
  selectedFile: File | null
}

export function AnalysisStep1({ onFileReady, selectedFile }: AnalysisStep1Props) {
  const { datasets, loading: datasetsLoading } = useDatasets()
  const [dragActive, setDragActive] = useState(false)
  const [uploadError, setUploadError] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [previewFile, setPreviewFile] = useState<{ name: string; size: string; columns: number } | null>(null)

  const parseCSVHeaders = (text: string): string[] => {
    const firstLine = text.split("\n")[0]
    return firstLine.split(",").map((col) => col.trim())
  }

  const validateAndProcessFile = async (file: File) => {
    setUploadError(null)

    if (!file.name.endsWith(".csv")) {
      setUploadError("Solo se permiten archivos CSV")
      return
    }

    if (file.size > 50 * 1024 * 1024) {
      setUploadError("El archivo no debe exceder 50 MB")
      return
    }

    try {
      const text = await file.text()
      const lines = text.split("\n").filter((l) => l.trim())

      if (lines.length < 10) {
        setUploadError("El CSV debe contener al menos 10 filas")
        return
      }

      const headers = parseCSVHeaders(text)
      if (headers.length < 2) {
        setUploadError("El CSV debe contener al menos 2 columnas")
        return
      }

      const sizeInMB = (file.size / (1024 * 1024)).toFixed(2)
      setPreviewFile({
        name: file.name,
        size: sizeInMB,
        columns: headers.length,
      })

      setUploading(true)
      try {
        await apiClient.uploadDataset(file)
      } catch {
        // Upload error is not critical - file is still in memory
      }

      onFileReady(file, headers, file.name)
    } catch (error) {
      setUploadError(error instanceof Error ? error.message : "Error procesando archivo")
    } finally {
      setUploading(false)
    }
  }

  const handleSelectExistingDataset = async (datasetId: string, datasetName: string) => {
    try {
      setUploadError(null)
      setDownloading(true)

      // Descargar el CSV
      const file = await apiClient.downloadDataset(datasetId)

      // Procesar el archivo
      const text = await file.text()
      const lines = text.split("\n").filter((l) => l.trim())

      if (lines.length < 10) {
        setUploadError("El dataset debe contener al menos 10 filas")
        return
      }

      const headers = parseCSVHeaders(text)
      if (headers.length < 2) {
        setUploadError("El dataset debe contener al menos 2 columnas")
        return
      }

      const sizeInMB = (file.size / (1024 * 1024)).toFixed(2)
      setPreviewFile({
        name: datasetName,
        size: sizeInMB,
        columns: headers.length,
      })

      onFileReady(file, headers, datasetName)
    } catch (error) {
      setUploadError(
        error instanceof Error ? error.message : "Error al descargar dataset"
      )
    } finally {
      setDownloading(false)
    }
  }

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndProcessFile(e.dataTransfer.files[0])
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      validateAndProcessFile(e.target.files[0])
    }
  }

  return (
    <div className="space-y-6">
      <div className="grid gap-6 lg:grid-cols-2">
        <div>
          <h3 className="text-sm font-semibold text-slate-300 mb-4 uppercase tracking-wide">
            Subir Nuevo CSV
          </h3>
          <Card
            className={`border-2 transition cursor-pointer ${
              dragActive
                ? "border-blue-500 bg-blue-900/20"
                : "border-dashed border-slate-600 bg-slate-800/30 hover:border-slate-500"
            }`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
          >
            <CardContent className="p-8">
              <div className="flex flex-col items-center gap-4 text-center">
                <div className="rounded-lg bg-slate-700/50 p-3">
                  <Upload className="h-6 w-6 text-slate-400" />
                </div>
                <div>
                  <p className="text-sm font-semibold text-slate-100">
                    Arrastra un archivo CSV aquí
                  </p>
                  <p className="text-xs text-slate-400 mt-1">o haz clic para seleccionar</p>
                </div>
                <input
                  type="file"
                  accept=".csv"
                  onChange={handleFileSelect}
                  disabled={uploading}
                  className="hidden"
                  id="csv-input"
                />
                <div className="w-full">
                  <Button
                    disabled={uploading}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
                    onClick={() => document.getElementById("csv-input")?.click()}
                  >
                    {uploading ? "Subiendo..." : "Seleccionar archivo"}
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>

          {previewFile && (
            <Card className="mt-4 border-emerald-700/50 bg-emerald-900/10">
              <CardContent className="p-4">
                <div className="flex items-start gap-3">
                  <File className="h-5 w-5 text-emerald-400 flex-shrink-0 mt-0.5" />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold text-emerald-300 truncate">
                      {previewFile.name}
                    </p>
                    <p className="text-xs text-slate-400 mt-1">
                      {previewFile.columns} columnas • {previewFile.size} MB
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}

          {uploadError && (
            <Card className="mt-4 border-rose-700/50 bg-rose-900/10">
              <CardContent className="p-4">
                <p className="text-sm text-rose-300">
                  <span className="font-semibold">Error:</span> {uploadError}
                </p>
              </CardContent>
            </Card>
          )}
        </div>

        <div>
          <h3 className="text-sm font-semibold text-slate-300 mb-4 uppercase tracking-wide">
            O Usar Dataset Guardado
          </h3>
          <Card className="border-slate-700 bg-slate-800/50">
            <CardContent className="p-6">
              {datasetsLoading || downloading ? (
                <p className="text-sm text-slate-400">
                  {datasetsLoading ? "Cargando datasets..." : "Descargando dataset..."}
                </p>
              ) : datasets.length > 0 ? (
                <div className="space-y-2 max-h-80 overflow-y-auto">
                  {datasets.map((dataset) => (
                    <button
                      key={dataset.dataset_id}
                      onClick={() =>
                        handleSelectExistingDataset(dataset.dataset_id, dataset.original_filename)
                      }
                      disabled={downloading}
                      className="w-full text-left p-3 rounded-lg bg-slate-700/30 hover:bg-slate-700/50 border border-slate-600 transition group disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-slate-100 truncate group-hover:text-blue-300">
                            {dataset.original_filename}
                          </p>
                          <p className="text-xs text-slate-400 mt-1">
                            {dataset.shape[0]} filas × {dataset.shape[1]} columnas • {dataset.memory_usage_mb.toFixed(2)} MB
                          </p>
                        </div>
                        <Download className="h-4 w-4 text-slate-400 flex-shrink-0 mt-1 group-hover:text-blue-300" />
                      </div>
                    </button>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">No hay datasets guardados</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}

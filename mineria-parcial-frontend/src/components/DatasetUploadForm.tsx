import { useState, useRef } from "react"
import { Upload, Loader2, CheckCircle, AlertCircle } from "lucide-react"
import { Button } from "@/components/ui/button"
import { apiClient } from "@/services/api"

interface DatasetUploadFormProps {
  onUploadSuccess?: () => void
}

export function DatasetUploadForm({ onUploadSuccess }: DatasetUploadFormProps) {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      if (!selectedFile.name.endsWith(".csv")) {
        setError("El archivo debe ser un CSV")
        setFile(null)
        return
      }
      setError(null)
      setFile(selectedFile)
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setError("Selecciona un archivo primero")
      return
    }

    setLoading(true)
    setError(null)
    setSuccess(false)

    try {
      const result = await apiClient.uploadDataset(file)
      setSuccess(true)
      setFile(null)
      if (fileInputRef.current) {
        fileInputRef.current.value = ""
      }

      setTimeout(() => {
        onUploadSuccess?.()
        setSuccess(false)
      }, 2000)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al subir el archivo")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* File Input */}
      <div className="rounded-lg border-2 border-dashed border-slate-600/50 bg-slate-800/30 p-8 text-center hover:border-slate-500 transition">
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv"
          onChange={handleFileChange}
          disabled={loading}
          className="hidden"
          id="file-input"
        />
        <label htmlFor="file-input" className="cursor-pointer">
          <div className="mb-4 flex justify-center">
            <div className="rounded-lg bg-slate-700/50 p-3">
              <Upload className="h-6 w-6 text-slate-300" />
            </div>
          </div>
          <p className="text-sm font-medium text-white">
            {file ? file.name : "Arrastra un archivo CSV o haz clic para seleccionar"}
          </p>
          <p className="mt-1 text-xs text-slate-400">Máximo 100 MB</p>
        </label>
      </div>

      {/* File Selected Info */}
      {file && (
        <div className="rounded-lg bg-blue-900/20 border border-blue-700/50 p-4">
          <p className="text-sm text-blue-300">
            <span className="font-medium">Archivo seleccionado:</span> {file.name}
          </p>
          <p className="mt-1 text-xs text-blue-300/70">
            {(file.size / 1024 / 1024).toFixed(2)} MB
          </p>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="rounded-lg bg-red-900/20 border border-red-700/50 p-4 flex gap-3">
          <AlertCircle className="h-5 w-5 text-red-400 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-red-300">{error}</p>
        </div>
      )}

      {/* Success Message */}
      {success && (
        <div className="rounded-lg bg-green-900/20 border border-green-700/50 p-4 flex gap-3">
          <CheckCircle className="h-5 w-5 text-green-400 flex-shrink-0 mt-0.5" />
          <p className="text-sm text-green-300">Dataset subido exitosamente</p>
        </div>
      )}

      {/* Upload Button */}
      <div className="flex gap-2">
        <Button
          onClick={handleUpload}
          disabled={!file || loading}
          className="flex-1 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white shadow-lg hover:shadow-xl transition disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? (
            <>
              <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              Subiendo...
            </>
          ) : (
            <>
              <Upload className="mr-2 h-4 w-4" />
              Subir Dataset
            </>
          )}
        </Button>
      </div>

      {/* Info */}
      <div className="rounded-lg bg-slate-800/50 p-4 text-xs text-slate-400 space-y-2">
        <p>
          <span className="font-medium text-slate-300">Formato requerido:</span> CSV con separador por comas
        </p>
        <p>
          <span className="font-medium text-slate-300">Requisitos:</span> La primera fila debe contener los nombres de las columnas
        </p>
      </div>
    </div>
  )
}

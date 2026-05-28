import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import { AppLayout } from "@/components/AppLayout"
import { PageLayout, PageContentCard, EmptyState, StatsGrid } from "@/components/PageLayout"
import { PageTable } from "@/components/PageTable"
import { Drawer } from "@/components/Drawer"
import { DatasetUploadForm } from "@/components/DatasetUploadForm"
import { TechniqueCard } from "@/components/TechniqueCard"
import { FilterBar } from "@/components/FilterBar"
import { Stepper } from "@/components/Stepper"
import { AnalysisStep1 } from "@/components/AnalysisStep1"
import { AnalysisStep2, type AnalysisConfig } from "@/components/AnalysisStep2"
import { AnalysisStep3 } from "@/components/AnalysisStep3"
import { Database, BarChart3, Clock, Upload, Lightbulb } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useState } from "react"
import { useDatasets } from "@/hooks/useDatasets"
import { useAnalysisHistory } from "@/hooks/useAnalysisHistory"
import { useTechniques } from "@/hooks/useTechniques"
import { apiClient } from "@/services/api"

function DatasetsPage() {
  const [uploadDrawerOpen, setUploadDrawerOpen] = useState(false)
  const { datasets, totalCount, currentPage, totalPages, loading, error, goToPage, nextPage, prevPage, refresh } = useDatasets()

  const columns = [
    { key: "original_filename", label: "Nombre" },
    {
      key: "shape",
      label: "Dimensiones",
      render: (value: unknown) => {
        const shape = value as [number, number]
        return `${shape[0]} filas × ${shape[1]} columnas`
      },
    },
    {
      key: "memory_usage_mb",
      label: "Tamaño",
      render: (value: unknown) => `${(value as number).toFixed(3)} MB`,
    },
    {
      key: "uploaded_at",
      label: "Cargado",
      render: (value: unknown) => new Date(value as string).toLocaleDateString("es-ES"),
    },
    {
      key: "status",
      label: "Estado",
      render: (value: unknown): React.ReactNode => (
        <span className="inline-flex items-center rounded-full bg-green-900/30 px-2 py-1 text-xs font-medium text-green-300">
          {String(value)}
        </span>
      ),
    },
  ]

  return (
    <PageLayout
      eyebrow="Datos"
      title="Datasets"
      description="Gestiona y explora tus conjuntos de datos"
      icon={<Database className="h-8 w-8" />}
      actions={
        <Button
          onClick={() => setUploadDrawerOpen(true)}
          className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white shadow-lg hover:shadow-xl transition"
        >
          <Upload className="mr-2 h-4 w-4" />
          Subir Dataset
        </Button>
      }
    >
      {datasets.length > 0 ? (
        <PageTable
          columns={columns}
          data={datasets}
          loading={loading}
          error={error}
          pagination={{
            currentPage,
            totalPages,
            loading,
            onPrevPage: prevPage,
            onNextPage: nextPage,
          }}
        />
      ) : (
        <PageContentCard>
          <EmptyState
            icon={Upload}
            title="No hay datasets"
            description="Comienza subiendo tu primer dataset para analizar"
            action={<Button variant="outline">Subir CSV</Button>}
          />
        </PageContentCard>
      )}

      <Drawer
        open={uploadDrawerOpen}
        onClose={() => setUploadDrawerOpen(false)}
        title="Subir Dataset"
        description="Carga un archivo CSV para comenzar el análisis"
      >
        <DatasetUploadForm onUploadSuccess={() => {
          setUploadDrawerOpen(false)
          refresh()
        }} />
      </Drawer>
    </PageLayout>
  )
}

function AnalysisPage() {
  const [currentStep, setCurrentStep] = useState(1)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [csvHeaders, setCsvHeaders] = useState<string[]>([])
  const [analysisConfig, setAnalysisConfig] = useState<AnalysisConfig | null>(null)

  const steps = [
    {
      id: 1,
      title: "Seleccionar CSV",
      description: "Sube un archivo CSV o elige uno guardado",
    },
    {
      id: 2,
      title: "Configurar Análisis",
      description: "Selecciona técnica y parámetros",
    },
    {
      id: 3,
      title: "Ranking de Features",
      description: "Visualiza y exporta resultados",
    },
  ]

  const handleFileReady = (file: File, headers: string[], datasetName: string) => {
    setSelectedFile(file)
    setCsvHeaders(headers)
    setCurrentStep(2)
  }

  const handleConfigureAnalysis = (config: AnalysisConfig) => {
    console.log("✅ handleConfigureAnalysis called with:", config)
    alert("handleConfigureAnalysis called, setting step to 3")
    setAnalysisConfig(config)
    setCurrentStep(3)
    console.log("AFTER setCurrentStep(3), currentStep should be 3 on next render")
  }

  const handleReset = () => {
    setCurrentStep(1)
    setSelectedFile(null)
    setCsvHeaders([])
    setAnalysisConfig(null)
  }

  return (
    <PageLayout
      eyebrow="Herramientas"
      title="Análisis de Selección"
      description="Ejecuta análisis de selección de características en pasos simples"
      icon={<BarChart3 className="h-8 w-8" />}
    >
      <div className="grid gap-8 lg:grid-cols-3">
        {/* Stepper */}
        <div className="lg:col-span-1">
          <Stepper steps={steps} currentStep={currentStep} />
        </div>

        {/* Content */}
        <div className="lg:col-span-2">
          {currentStep === 1 && (
            <AnalysisStep1
              onFileReady={handleFileReady}
              selectedFile={selectedFile}
            />
          )}

          {currentStep === 2 && (
            <AnalysisStep2
              file={selectedFile}
              headers={csvHeaders}
              onConfigured={handleConfigureAnalysis}
              onBack={() => setCurrentStep(1)}
            />
          )}

          {currentStep === 3 && analysisConfig && (
            <AnalysisStep3
              config={analysisConfig}
              onReset={handleReset}
              onBack={() => setCurrentStep(2)}
            />
          )}

          {currentStep === 3 && !analysisConfig && (
            <div className="text-center py-12">
              <p className="text-rose-300">Error: Configuración incompleta</p>
              <button onClick={() => setCurrentStep(2)} className="mt-4 text-blue-400">
                Volver a Step 2
              </button>
            </div>
          )}
        </div>
      </div>
    </PageLayout>
  )
}

function HistoryPage() {
  const { jobs, totalCount, currentPage, totalPages, loading, error, statusFilter, setStatusFilter, nextPage, prevPage } = useAnalysisHistory()

  const completedCount = jobs.filter((j) => j.status === "completed").length
  const failedCount = jobs.filter((j) => j.status === "failed").length
  const processingCount = jobs.filter((j) => j.status === "processing").length

  const columns = [
    { key: "filename", label: "Dataset" },
    { key: "technique", label: "Técnica" },
    { key: "target_variable", label: "Variable Objetivo" },
    {
      key: "status",
      label: "Estado",
      render: (value: unknown) => {
        const status = value as string
        const statusColors = {
          completed: "bg-green-900/30 text-green-300",
          processing: "bg-blue-900/30 text-blue-300",
          failed: "bg-red-900/30 text-red-300",
          pending: "bg-yellow-900/30 text-yellow-300",
        }
        return (
          <span className={`inline-flex items-center rounded-full px-2 py-1 text-xs font-medium ${statusColors[status as keyof typeof statusColors] || "bg-slate-700 text-slate-300"}`}>
            {status}
          </span>
        )
      },
    },
    {
      key: "created_at",
      label: "Creado",
      render: (value: unknown) => new Date(value as string).toLocaleDateString("es-ES"),
    },
    {
      key: "execution_time_seconds",
      label: "Tiempo",
      render: (value: unknown) => (value ? `${value}s` : "—"),
    },
  ]

  return (
    <PageLayout
      eyebrow="Registro"
      title="Historial"
      description="Revisa todos tus análisis anteriores"
      icon={<Clock className="h-8 w-8" />}
    >
      <StatsGrid
        stats={[
          { label: "Total de análisis", value: totalCount, icon: BarChart3 },
          { label: "Completados", value: completedCount, icon: Database },
          { label: "En progreso", value: processingCount, icon: Clock },
          { label: "Fallidos", value: failedCount, icon: Database },
        ]}
      />

      <PageContentCard title="Filtros" description="Filtra por estado del análisis">
        <div className="flex gap-2 flex-wrap">
          {["", "completed", "processing", "failed", "pending"].map((status) => (
            <Button
              key={status || "all"}
              variant={statusFilter === (status || undefined) ? "default" : "outline"}
              size="sm"
              onClick={() => setStatusFilter(status || undefined)}
              className={
                statusFilter === (status || undefined)
                  ? "bg-gradient-to-r from-blue-500 to-cyan-500 text-white"
                  : "border-slate-600 text-slate-300 hover:bg-slate-700"
              }
            >
              {status || "Todos"}
            </Button>
          ))}
        </div>
      </PageContentCard>

      {jobs.length > 0 ? (
        <PageTable
          columns={columns}
          data={jobs}
          loading={loading}
          error={error}
          pagination={{
            currentPage,
            totalPages,
            loading,
            onPrevPage: prevPage,
            onNextPage: nextPage,
          }}
        />
      ) : (
        <PageContentCard title="Historial de Análisis">
          <EmptyState
            icon={Clock}
            title="Sin historial"
            description="Los análisis que ejecutes aparecerán aquí"
            action={<Button variant="outline">Crear Análisis</Button>}
          />
        </PageContentCard>
      )}
    </PageLayout>
  )
}

function TechniquesPage() {
  const { techniques, filters, setFilters } = useTechniques()

  const filterGroups = [
    {
      label: "Tipo de Entrada",
      key: "input",
      options: [
        { value: "", label: "Todas" },
        { value: "numerical", label: "Numérica" },
        { value: "categorical", label: "Categórica" },
      ],
      value: filters.input,
      onChange: (value: string) => setFilters({ input: value }),
    },
    {
      label: "Tipo de Salida",
      key: "output",
      options: [
        { value: "", label: "Todas" },
        { value: "numerical", label: "Numérica" },
        { value: "categorical", label: "Categórica" },
      ],
      value: filters.output,
      onChange: (value: string) => setFilters({ output: value }),
    },
    {
      label: "Tipo de Método",
      key: "method",
      options: [
        { value: "", label: "Todos" },
        { value: "filter", label: "Filter" },
        { value: "wrapper", label: "Wrapper" },
        { value: "embedded", label: "Embedded" },
      ],
      value: filters.method,
      onChange: (value: string) => setFilters({ method: value }),
    },
    {
      label: "Complejidad",
      key: "complexity",
      options: [
        { value: "", label: "Todas" },
        { value: "low", label: "Baja" },
        { value: "medium", label: "Media" },
        { value: "high", label: "Alta" },
      ],
      value: filters.complexity,
      onChange: (value: string) => setFilters({ complexity: value }),
    },
  ]

  return (
    <PageLayout
      eyebrow="Herramientas"
      title="Técnicas de Selección"
      description="Explora las 14 técnicas disponibles para selección de características"
      icon={<Lightbulb className="h-8 w-8" />}
    >
      <FilterBar
        filters={filterGroups}
        onReset={() => setFilters({ input: "", output: "", method: "", complexity: "" })}
      />

      {/* Techniques Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {techniques.map((technique) => (
          <TechniqueCard key={technique.id} technique={technique} />
        ))}
      </div>
    </PageLayout>
  )
}

export function App() {
  return (
    <BrowserRouter>
      <AppLayout>
        <Routes>
          <Route path="/datasets" element={<DatasetsPage />} />
          <Route path="/analysis" element={<AnalysisPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/techniques" element={<TechniquesPage />} />
          <Route path="/" element={<Navigate to="/analysis" replace />} />
          <Route path="*" element={<Navigate to="/analysis" replace />} />
        </Routes>
      </AppLayout>
    </BrowserRouter>
  )
}

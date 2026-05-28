const API_BASE_URL_V1 = "http://localhost:8000/api/v1"
const API_BASE_URL_FEATURES = "http://localhost:8000/api"

// Legacy API interfaces
export interface Dataset {
  dataset_id: string
  filename: string
  original_filename: string
  shape: [number, number]
  total_rows: number
  total_columns: number
  uploaded_at: string
  memory_usage_mb: number
  status: string
}

export interface DatasetsResponse {
  datasets: Dataset[]
  count: number
  limit: number
  offset: number
}

export interface AnalysisJob {
  job_id: string
  dataset_id: string
  filename: string
  technique: string
  target_variable: string
  status: string
  created_at: string
  completed_at: string | null
  execution_time_seconds: number | null
  selected_features: string[] | null
  error_message: string | null
}

export interface AnalysisJobsResponse {
  jobs: AnalysisJob[]
  count: number
  limit: number
  offset: number
}

export interface Technique {
  id: string
  name: string
  description: string
  suitable_for_input: string
  suitable_for_output: string
  mathematical_model: string
  complexity: "low" | "medium" | "high"
  execution_time_seconds: string
  conditions_of_use: string
  pros: string[]
  cons: string[]
  parameters: Record<string, string>
  reference: string
  method_type: "filter" | "wrapper" | "embedded"
  alternative_algorithms: string[]
}

export interface TechniquesResponse {
  techniques: Record<string, Technique>
  total: number
  grouped_by_input_output: Record<string, Record<string, Technique>>
}

export interface RecommendedTechniquesResponse {
  dataset_id: string
  input_type: string
  output_type: string
  recommended_techniques: Record<string, Omit<Technique, "description" | "pros" | "cons" | "parameters">>
  count: number
}

// New /api/features/* API interfaces
export interface FeatureRank {
  rank: number
  feature: string
  raw_score: number
  normalized_score: number
  selected: boolean
}

export interface NormalizedResponse {
  status: "success" | "error"
  data: {
    method: string
    input_type: "numerical" | "categorical" | "mixed"
    target_type: "numerical" | "categorical"
    task_type: "regression" | "classification"
    selection_type: "embedded" | "wrapper" | "filter" | "tree" | "ensemble" | "boosting" | "hybrid"
    score_type: "coefficient" | "ranking" | "importance" | "gain" | "information" | "correlation" | "relevance" | "statistic"
    ranking: FeatureRank[]
    selected_features: string[]
    metadata: {
      execution_time_ms: number
      warnings: string[]
    }
  }
  execution_details: {
    technique: string
    k: number
    num_selected: number
    num_features: number
    dataset_rows: number
  }
  error?: { detail: string; code: string; suggestion?: string }
}

export interface TechniqueNew {
  id: string
  name: string
  description: string
  category: "embedded" | "wrapper" | "filter" | "tree" | "ensemble" | "boosting" | "hybrid"
  compatible_input_types: ("numerical" | "categorical")[]
  compatible_target_types: ("numerical" | "categorical")[]
  compatible_task_types: ("regression" | "classification")[]
  score_type: string
  computational_complexity: string
  best_for: string
}

export interface TechniquesNewResponse {
  status: "success"
  count: number
  techniques: TechniqueNew[]
}

export interface ExportErrorResponse {
  status: "error"
  detail: string
  code: string
  suggestion?: string
}

export const apiClient = {
  // Legacy API methods
  async getTechniques(): Promise<TechniquesResponse> {
    const response = await fetch(`${API_BASE_URL_V1}/techniques`)
    if (!response.ok) throw new Error(`Failed to fetch techniques: ${response.statusText}`)
    return response.json()
  },

  async getTechniqueDetails(techniqueId: string): Promise<Technique> {
    const response = await fetch(`${API_BASE_URL_V1}/techniques/${techniqueId}`)
    if (!response.ok) throw new Error(`Failed to fetch technique details: ${response.statusText}`)
    return response.json()
  },

  async recommendTechniques(datasetId: string, targetVariable: string): Promise<RecommendedTechniquesResponse> {
    const params = new URLSearchParams({
      dataset_id: datasetId,
      target_variable: targetVariable,
    })
    const response = await fetch(`${API_BASE_URL_V1}/techniques/recommend?${params}`)
    if (!response.ok) throw new Error(`Failed to recommend techniques: ${response.statusText}`)
    return response.json()
  },
  async getDatasets(limit: number = 10, offset: number = 0): Promise<DatasetsResponse> {
    const response = await fetch(`${API_BASE_URL_V1}/datasets?limit=${limit}&offset=${offset}`)
    if (!response.ok) throw new Error(`Failed to fetch datasets: ${response.statusText}`)
    return response.json()
  },

  async getAnalysisJobs(
    limit: number = 50,
    offset: number = 0,
    filters?: { status?: string; dataset_id?: string }
  ): Promise<AnalysisJobsResponse> {
    const params = new URLSearchParams()
    params.append("limit", limit.toString())
    params.append("offset", offset.toString())
    if (filters?.status) params.append("status", filters.status)
    if (filters?.dataset_id) params.append("dataset_id", filters.dataset_id)

    const response = await fetch(`${API_BASE_URL_V1}/analysis/jobs?${params}`)
    if (!response.ok) throw new Error(`Failed to fetch analysis jobs: ${response.statusText}`)
    return response.json()
  },

  async uploadDataset(file: File): Promise<Dataset> {
    const formData = new FormData()
    formData.append("file", file)

    const response = await fetch(`${API_BASE_URL_V1}/datasets/upload`, {
      method: "POST",
      body: formData,
    })
    if (!response.ok) throw new Error(`Failed to upload dataset: ${response.statusText}`)
    return response.json()
  },

  async getDatasetStatistics(datasetId: string) {
    const response = await fetch(`${API_BASE_URL_V1}/datasets/${datasetId}/statistics`)
    if (!response.ok) throw new Error(`Failed to fetch statistics: ${response.statusText}`)
    return response.json()
  },

  async downloadDataset(datasetId: string): Promise<File> {
    const response = await fetch(`${API_BASE_URL_V1}/datasets/${datasetId}/download`)
    if (!response.ok) throw new Error(`Failed to download dataset: ${response.statusText}`)
    const blob = await response.blob()
    return new File([blob], `dataset-${datasetId}.csv`, { type: 'text/csv' })
  },

  async executeAnalysis(payload: {
    dataset_id: string
    technique: string
    target_variable: string
    n_features_to_select?: number
    test_size?: number
    random_state?: number
    parameters?: Record<string, unknown>
  }) {
    const response = await fetch(`${API_BASE_URL_V1}/analysis/execute`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error(`Failed to execute analysis: ${response.statusText}`)
    return response.json()
  },

  // New /api/features/* API methods
  async getFeatureTechniques(): Promise<TechniquesNewResponse> {
    const response = await fetch(`${API_BASE_URL_V1}/techniques`)
    if (!response.ok) throw new Error(`Failed to fetch feature techniques: ${response.statusText}`)
    const data = await response.json()

    // Transform legacy Technique format to TechniqueNew
    const techniques: TechniqueNew[] = Object.values(data.techniques || {}).map((tech: any) => ({
      id: tech.id,
      name: tech.name,
      description: tech.description,
      category: tech.method_type || 'filter',
      compatible_input_types: tech.suitable_for_input ? [tech.suitable_for_input] : ['numerical', 'categorical'],
      compatible_target_types: tech.suitable_for_output ? [tech.suitable_for_output] : ['numerical', 'categorical'],
      compatible_task_types: [
        tech.suitable_for_output === 'numerical' ? 'regression' : 'classification',
        tech.suitable_for_output === 'categorical' ? 'classification' : 'regression'
      ].filter(t => t !== undefined),
      score_type: 'importance',
      computational_complexity: tech.complexity || 'medium',
      best_for: tech.conditions_of_use?.split('\n')[0] || 'General feature selection'
    }))

    return {
      status: 'success',
      count: techniques.length,
      techniques
    }
  },

  async analyzeFeaturesByTechnique(techniqueId: string, formData: FormData): Promise<NormalizedResponse> {
    const endpoint = techniqueId.replace(/_/g, '-')
    const url = `http://localhost:8000/api/techniques/${endpoint}`
    console.log("Fetching from:", url)
    const response = await fetch(url, {
      method: "POST",
      body: formData,
    })
    const data = await response.json()
    if (!response.ok) {
      throw { status: response.status, ...data }
    }
    return data
  },

  async exportReducedDataset(formData: FormData, format: "csv" | "json"): Promise<Blob> {
    const fd = new FormData()
    fd.append("file", formData.get("file") as File)
    fd.append("target_column", formData.get("target_column") as string)
    fd.append("technique", formData.get("technique") as string)
    fd.append("k", formData.get("k") as string)
    fd.append("task_type", formData.get("task_type") as string)
    fd.append("format", format)

    const response = await fetch(`${API_BASE_URL_FEATURES}/export/reduced-dataset`, {
      method: "POST",
      body: fd,
    })
    if (!response.ok) throw new Error(`Failed to export dataset: ${response.statusText}`)
    return response.blob()
  },

  async exportFeatureImportance(formData: FormData, format: "csv" | "json"): Promise<Blob> {
    const fd = new FormData()
    fd.append("file", formData.get("file") as File)
    fd.append("target_column", formData.get("target_column") as string)
    fd.append("technique", formData.get("technique") as string)
    fd.append("k", formData.get("k") as string)
    fd.append("task_type", formData.get("task_type") as string)
    fd.append("format", format)

    const response = await fetch(`${API_BASE_URL_FEATURES}/export/feature-importance`, {
      method: "POST",
      body: fd,
    })
    if (!response.ok) throw new Error(`Failed to export feature importance: ${response.statusText}`)
    return response.blob()
  },

  async exportAnalysisSummary(formData: FormData): Promise<object> {
    const response = await fetch(`${API_BASE_URL_FEATURES}/export/analysis-summary`, {
      method: "POST",
      body: formData,
    })
    if (!response.ok) throw new Error(`Failed to export analysis summary: ${response.statusText}`)
    return response.json()
  },
}

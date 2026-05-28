export type JobStatus = "pending" | "queued" | "processing" | "completed" | "failed"

export type ExportFormat = "csv" | "parquet" | "json"

export type VariableType = "numerical" | "categorical" | "mixed" | string

export interface Technique {
  id: string
  name: string
  category?: string
  description?: string
  mathematical_model?: string
  complexity?: "low" | "medium" | "high" | string
  conditions_of_use?: string
  pros?: string[]
  cons?: string[]
  parameters?: Record<string, unknown>
}

export interface TechniquesResponse {
  techniques: Record<string, Technique>
}

export interface RecommendationResponse {
  dataset_id: string
  input_type: VariableType
  output_type: VariableType
  recommended_techniques: Record<string, Technique>
  count: number
}

export interface UploadResponse {
  dataset_id: string
  filename: string
  status: string
  message: string
  shape: [number, number]
  estimated_processing_time_seconds?: number
}

export interface DatasetListItem {
  dataset_id: string
  filename: string
  original_filename?: string
  shape: [number, number]
  total_rows: number
  total_columns: number
  uploaded_at?: string
  memory_usage_mb?: number
  status: string
}

export interface DatasetsResponse {
  datasets: DatasetListItem[]
  count: number
  limit?: number
  offset?: number
}

export interface DeleteDatasetResponse {
  message: string
  dataset_id: string
  jobs_deleted: number
}

export interface DatasetColumn {
  name: string
  dtype: string
  variable_type: VariableType
  null_count: number
  null_percentage: number
  unique_values: number
}

export interface DatasetPreview {
  dataset_id: string
  filename: string
  shape: [number, number]
  columns: DatasetColumn[]
  memory_usage_mb?: number
  uploaded_at?: string
  preview?: Record<string, unknown>[]
  data?: Record<string, unknown>[]
  rows?: Record<string, unknown>[]
}

export interface DatasetStatistics {
  dataset_id: string
  total_rows: number
  total_columns: number
  numerical_columns: string[]
  categorical_columns: string[]
  missing_values: Record<string, number>
  column_stats: Record<string, Record<string, number | string | null>>
}

export interface QualityReport {
  dataset_id: string
  summary: {
    shape: [number, number]
    numerical_features: string[]
    categorical_features: string[]
    missing_count: Record<string, number>
    duplicate_rows: number
    memory_usage_mb?: number
    dtypes: Record<string, string>
  }
  preprocessing_suggestions: {
    handle_missing: string[]
    handle_categorical: string[]
    handle_outliers: string[]
    feature_engineering: string[]
  }
}

export interface ExecuteAnalysisRequest {
  dataset_id: string
  technique: string
  target_variable: string
  n_features_to_select: number
  test_size: number
  random_state: number
  parameters: Record<string, unknown> | null
}

export interface ExecuteAnalysisResponse {
  job_id: string
  dataset_id: string
  technique: string
  status: JobStatus
  message: string
}

export interface JobStatusResponse {
  job_id: string
  dataset_id: string
  technique: string
  target_variable: string
  status: JobStatus
  created_at?: string
  completed_at?: string
  execution_time_seconds?: number
  message?: string
  detail?: string
}

export interface AnalysisJobListItem {
  job_id: string
  dataset_id: string
  filename?: string
  technique: string
  target_variable: string
  status: JobStatus
  created_at: string
  completed_at?: string | null
  execution_time_seconds?: number | null
  selected_features?: string[] | null
  error_message?: string | null
}

export interface AnalysisJobsResponse {
  jobs: AnalysisJobListItem[]
  count: number
  limit?: number
  offset?: number
}

export interface DeleteJobResponse {
  message: string
  job_id: string
}

export interface FeatureImportance {
  feature_name: string
  importance_score: number
  rank: number
}

export interface AnalysisResults {
  job_id: string
  dataset_id: string
  technique_used: string
  target_variable: string
  selected_features: string[]
  feature_importances: FeatureImportance[]
  model_accuracy?: number
  model_precision?: number
  model_recall?: number
  model_f1?: number
  execution_time_seconds?: number
  created_at?: string
}

export interface ExportResponse {
  file_name: string
  file_size_mb: number
  download_url: string
  expires_in_hours: number
  created_at: string
}

export interface HistoryItem {
  jobId: string
  datasetId: string
  filename?: string
  technique: string
  targetVariable: string
  status: JobStatus
  createdAt: string
  completedAt?: string
  executionTimeSeconds?: number
  selectedFeatures?: string[]
}

import { useState, useCallback, useEffect } from "react"
import { apiClient, Dataset, DatasetsResponse } from "@/services/api"

export function useDatasets() {
  const [datasets, setDatasets] = useState<Dataset[]>([])
  const [totalCount, setTotalCount] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  
  const pageSize = 10

  const fetchDatasets = useCallback(async (page: number) => {
    setLoading(true)
    setError(null)
    try {
      const offset = (page - 1) * pageSize
      const response: DatasetsResponse = await apiClient.getDatasets(pageSize, offset)
      setDatasets(response.datasets)
      setTotalCount(response.count)
      setCurrentPage(page)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch datasets")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchDatasets(1)
  }, [fetchDatasets])

  const totalPages = Math.ceil(totalCount / pageSize)

  return {
    datasets,
    totalCount,
    currentPage,
    totalPages,
    pageSize,
    loading,
    error,
    goToPage: fetchDatasets,
    nextPage: () => fetchDatasets(Math.min(currentPage + 1, totalPages)),
    prevPage: () => fetchDatasets(Math.max(currentPage - 1, 1)),
    refresh: () => fetchDatasets(currentPage),
  }
}

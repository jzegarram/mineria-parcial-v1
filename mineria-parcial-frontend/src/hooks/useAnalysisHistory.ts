import { useState, useCallback, useEffect } from "react"
import { apiClient, AnalysisJob, AnalysisJobsResponse } from "@/services/api"

export function useAnalysisHistory() {
  const [jobs, setJobs] = useState<AnalysisJob[]>([])
  const [totalCount, setTotalCount] = useState(0)
  const [currentPage, setCurrentPage] = useState(1)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [statusFilter, setStatusFilter] = useState<string | undefined>()
  
  const pageSize = 10

  const fetchJobs = useCallback(async (page: number, status?: string) => {
    setLoading(true)
    setError(null)
    try {
      const offset = (page - 1) * pageSize
      const response: AnalysisJobsResponse = await apiClient.getAnalysisJobs(
        pageSize,
        offset,
        { status }
      )
      setJobs(response.jobs)
      setTotalCount(response.count)
      setCurrentPage(page)
      setStatusFilter(status)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch analysis history")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchJobs(1, statusFilter)
  }, [statusFilter, fetchJobs])

  const totalPages = Math.ceil(totalCount / pageSize)

  return {
    jobs,
    totalCount,
    currentPage,
    totalPages,
    pageSize,
    loading,
    error,
    statusFilter,
    goToPage: (page: number) => fetchJobs(page, statusFilter),
    nextPage: () => fetchJobs(Math.min(currentPage + 1, totalPages), statusFilter),
    prevPage: () => fetchJobs(Math.max(currentPage - 1, 1), statusFilter),
    setStatusFilter: (status: string | undefined) => fetchJobs(1, status),
    refresh: () => fetchJobs(currentPage, statusFilter),
  }
}

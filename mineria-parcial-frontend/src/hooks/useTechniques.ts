import { useState, useCallback, useEffect } from "react"
import { apiClient, Technique } from "@/services/api"

export function useTechniques() {
  const [techniques, setTechniques] = useState<Technique[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [filters, setFilters] = useState({
    input: "",
    output: "",
    method: "",
    complexity: "",
  })

  const fetchTechniques = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await apiClient.getTechniques()
      setTechniques(Object.values(response.techniques))
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch techniques")
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchTechniques()
  }, [fetchTechniques])

  const filteredTechniques = techniques.filter((tech) => {
    if (filters.input && tech.suitable_for_input !== filters.input) return false
    if (filters.output && tech.suitable_for_output !== filters.output) return false
    if (filters.method && tech.method_type !== filters.method) return false
    if (filters.complexity && tech.complexity !== filters.complexity) return false
    return true
  })

  return {
    techniques: filteredTechniques,
    allTechniques: techniques,
    loading,
    error,
    filters,
    setFilters: (newFilters: Partial<typeof filters>) =>
      setFilters((prev) => ({ ...prev, ...newFilters })),
    refresh: fetchTechniques,
  }
}

import { useEffect, useState } from "react"
import { apiClient, type TechniqueNew } from "@/services/api"

let techniquesCache: TechniqueNew[] | null = null

export function useFeatureTechniques() {
  const [techniques, setTechniques] = useState<TechniqueNew[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (techniquesCache) {
      setTechniques(techniquesCache)
      setLoading(false)
      return
    }

    const fetchTechniques = async () => {
      try {
        setLoading(true)
        const response = await apiClient.getFeatureTechniques()
        setTechniques(response.techniques)
        techniquesCache = response.techniques
      } catch (err) {
        setError(err instanceof Error ? err.message : "Error fetching techniques")
      } finally {
        setLoading(false)
      }
    }

    fetchTechniques()
  }, [])

  return { techniques, loading, error }
}

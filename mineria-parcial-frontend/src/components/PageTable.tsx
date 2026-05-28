import { ChevronLeft, ChevronRight, Loader2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"

interface Pagination {
  currentPage: number
  totalPages: number
  loading: boolean
  onPrevPage: () => void
  onNextPage: () => void
}

interface PageTableProps {
  columns: Array<{
    key: string
    label: string
    render?: (value: unknown, item: unknown) => React.ReactNode
  }>
  data: unknown[]
  pagination: Pagination
  loading?: boolean
  error?: string | null
}

export function PageTable({
  columns,
  data,
  pagination,
  loading,
  error,
}: PageTableProps) {
  if (error) {
    return (
      <Card className="border-red-700/50 bg-red-900/20">
        <CardContent className="p-6 text-center">
          <p className="text-red-300">Error: {error}</p>
        </CardContent>
      </Card>
    )
  }

  if (loading && data.length === 0) {
    return (
      <Card className="border-slate-700/50 bg-slate-800/50">
        <CardContent className="p-12 text-center">
          <Loader2 className="mx-auto h-6 w-6 text-slate-400 animate-spin" />
          <p className="mt-2 text-slate-400">Cargando...</p>
        </CardContent>
      </Card>
    )
  }

  if (data.length === 0) {
    return (
      <Card className="border-slate-700/50 bg-slate-800/50">
        <CardContent className="p-12 text-center">
          <p className="text-slate-400">No hay datos para mostrar</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-4">
      <Card className="border-slate-700/50 bg-slate-800/50 backdrop-blur-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-700/50 bg-slate-900/50">
                {columns.map((col) => (
                  <th key={col.key} className="px-6 py-3 text-left font-semibold text-slate-300">
                    {col.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.map((item, idx) => (
                <tr
                  key={idx}
                  className="border-b border-slate-700/30 hover:bg-slate-700/20 transition"
                >
                  {columns.map((col) => (
                    <td key={col.key} className="px-6 py-4 text-slate-300">
                      {col.render
                        ? col.render((item as Record<string, unknown>)[col.key], item)
                        : String((item as Record<string, unknown>)[col.key] ?? "")}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <div className="flex items-center justify-between rounded-lg bg-slate-800/50 p-4 backdrop-blur-sm">
        <p className="text-sm text-slate-400">
          Página {pagination.currentPage} de {pagination.totalPages}
        </p>
        <div className="flex gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={pagination.onPrevPage}
            disabled={pagination.currentPage === 1 || pagination.loading}
            className="border-slate-600 text-slate-300 hover:bg-slate-700"
          >
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={pagination.onNextPage}
            disabled={pagination.currentPage === pagination.totalPages || pagination.loading}
            className="border-slate-600 text-slate-300 hover:bg-slate-700"
          >
            <ChevronRight className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  )
}

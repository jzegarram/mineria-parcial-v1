import { ChevronRight, RotateCcw } from "lucide-react"

interface FilterOption {
  value: string
  label: string
}

interface FilterGroup {
  label: string
  key: string
  options: FilterOption[]
  value: string
  onChange: (value: string) => void
}

interface FilterBarProps {
  filters: FilterGroup[]
  onReset?: () => void
}

export function FilterBar({ filters, onReset }: FilterBarProps) {
  return (
    <div className="bg-gradient-to-r from-slate-800 to-slate-800/80 backdrop-blur-sm border border-slate-700 rounded-lg p-4">
      <div className="flex items-center gap-3 flex-wrap">
        {/* Filtros */}
        {filters.map((filter, index) => (
          <div key={filter.key} className="flex items-center gap-3">
            <div className="space-y-1">
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wide">
                {filter.label}
              </label>
              <select
                value={filter.value}
                onChange={(e) => filter.onChange(e.target.value)}
                className="px-4 py-2 rounded-lg bg-slate-700/50 border border-slate-600 text-white text-sm font-medium hover:bg-slate-700 transition focus:outline-none focus:ring-2 focus:ring-blue-500 cursor-pointer"
              >
                {filter.options.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Flecha solo entre Entrada y Salida */}
            {index === 0 && filters.length > 1 && (
              <ChevronRight className="h-5 w-5 text-slate-600 mt-6" />
            )}
          </div>
        ))}

        {/* Separador */}
        <div className="hidden sm:block h-12 w-px bg-slate-700 mx-1" />

        {/* Botón limpiar filtros */}
        {onReset && (
          <button
            onClick={onReset}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-slate-700/30 hover:bg-slate-700/50 border border-slate-600 text-slate-300 text-sm font-medium transition mt-6 sm:mt-0"
          >
            <RotateCcw className="h-4 w-4" />
            <span>Limpiar</span>
          </button>
        )}
      </div>
    </div>
  )
}

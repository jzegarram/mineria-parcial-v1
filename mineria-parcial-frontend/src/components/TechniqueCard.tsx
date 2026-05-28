import { Technique } from "@/services/api"
import { Card, CardContent } from "@/components/ui/card"
import { ChevronDown } from "lucide-react"
import { useState } from "react"

interface TechniqueCardProps {
  technique: Technique
  onSelect?: (techniqueId: string) => void
}

export function TechniqueCard({ technique, onSelect }: TechniqueCardProps) {
  const [expanded, setExpanded] = useState(false)

  const complexityColor = {
    low: "bg-emerald-900/40 text-emerald-200 border-emerald-700/60",
    medium: "bg-amber-900/40 text-amber-200 border-amber-700/60",
    high: "bg-rose-900/40 text-rose-200 border-rose-700/60",
  }

  const methodColor = {
    filter: "bg-sky-900/40 text-sky-200 border-sky-700/60",
    wrapper: "bg-violet-900/40 text-violet-200 border-violet-700/60",
    embedded: "bg-fuchsia-900/40 text-fuchsia-200 border-fuchsia-700/60",
  }

  const inputOutputColor = {
    numerical: "bg-cyan-900/40 text-cyan-200 border-cyan-700/60",
    categorical: "bg-orange-900/40 text-orange-200 border-orange-700/60",
  }

  return (
    <Card className="border-slate-600 bg-gradient-to-br from-slate-750 to-slate-800 backdrop-blur-sm hover:shadow-xl hover:shadow-blue-900/20 transition overflow-hidden">
      <CardContent className="p-6 space-y-4">
        {/* Header */}
        <div className="space-y-2 pb-2">
          <h3 className="text-lg font-bold text-white">{technique.name}</h3>
          <p className="text-sm text-slate-300">{technique.description}</p>
        </div>

        {/* Specs Grid */}
        <div className="grid grid-cols-2 gap-3 py-3 border-y border-slate-700/50">
          <div className="space-y-1">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">Entrada</p>
            <p
              className={`inline-block px-3 py-1 rounded text-sm font-semibold border ${inputOutputColor[technique.suitable_for_input as keyof typeof inputOutputColor]}`}
            >
              {technique.suitable_for_input}
            </p>
          </div>
          <div className="space-y-1">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">Salida</p>
            <p
              className={`inline-block px-3 py-1 rounded text-sm font-semibold border ${inputOutputColor[technique.suitable_for_output as keyof typeof inputOutputColor]}`}
            >
              {technique.suitable_for_output}
            </p>
          </div>
          <div className="space-y-1">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">Método</p>
            <p
              className={`inline-block px-3 py-1 rounded text-sm font-semibold border ${methodColor[technique.method_type as keyof typeof methodColor]}`}
            >
              {technique.method_type}
            </p>
          </div>
          <div className="space-y-1">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">Complejidad</p>
            <p
              className={`inline-block px-3 py-1 rounded text-sm font-semibold border ${complexityColor[technique.complexity as keyof typeof complexityColor]}`}
            >
              {technique.complexity}
            </p>
          </div>
        </div>

        {/* Tiempo de ejecución */}
        <div className="flex items-center justify-between text-sm">
          <span className="text-slate-400">Tiempo estimado:</span>
          <span className="font-semibold text-slate-200">{technique.execution_time_seconds}</span>
        </div>

        {/* Expandible Details */}
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-2 text-sm text-slate-400 hover:text-slate-300 transition w-full py-2"
        >
          <ChevronDown
            className={`h-4 w-4 transition-transform ${expanded ? "rotate-180" : ""}`}
          />
          {expanded ? "Ocultar detalles" : "Ver detalles"}
        </button>

        {expanded && (
          <div className="space-y-4 pt-4 border-t border-slate-700/50">
            {/* Pros & Cons */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-xs font-semibold text-emerald-300 mb-2">Ventajas</p>
                <ul className="text-xs text-slate-300 space-y-1">
                  {technique.pros.map((pro, i) => (
                    <li key={i}>✓ {pro}</li>
                  ))}
                </ul>
              </div>
              <div>
                <p className="text-xs font-semibold text-rose-300 mb-2">Desventajas</p>
                <ul className="text-xs text-slate-300 space-y-1">
                  {technique.cons.map((con, i) => (
                    <li key={i}>✗ {con}</li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Mathematical Model */}
            <div>
              <p className="text-xs font-semibold text-slate-300 mb-2">Modelo Matemático</p>
              <code className="block text-xs bg-slate-900/50 p-3 rounded border border-slate-700 text-slate-200 overflow-x-auto font-mono">
                {technique.mathematical_model}
              </code>
            </div>

            {/* Conditions */}
            <div>
              <p className="text-xs font-semibold text-slate-300 mb-2">Condiciones de Uso</p>
              <p className="text-xs text-slate-300 whitespace-pre-wrap">{technique.conditions_of_use}</p>
            </div>

            {/* Alternatives */}
            {technique.alternative_algorithms.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-slate-300 mb-2">Algoritmos Alternativos</p>
                <div className="flex flex-wrap gap-2">
                  {technique.alternative_algorithms.map((algo, i) => (
                    <span
                      key={i}
                      className="px-2 py-1 rounded text-xs bg-slate-700/50 text-slate-300 border border-slate-600"
                    >
                      {algo}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Reference */}
            {technique.reference && (
              <div>
                <p className="text-xs font-semibold text-slate-300 mb-2">Referencia</p>
                <p className="text-xs text-slate-400 italic">{technique.reference}</p>
              </div>
            )}

            {/* Select Button */}
            {onSelect && (
              <button
                onClick={() => onSelect(technique.id)}
                className="w-full mt-4 px-4 py-2 bg-gradient-to-r from-blue-600 to-cyan-600 hover:from-blue-700 hover:to-cyan-700 text-white rounded font-semibold text-sm transition shadow-lg"
              >
                Seleccionar Técnica
              </button>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}

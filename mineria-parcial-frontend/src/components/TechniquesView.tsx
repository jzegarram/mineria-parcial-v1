import { useState } from "react"
import { ChevronDown, Grid3x3, Layers, Tags, TrendingUp } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { categoriesByType, categoryLabels, CategoryKey, TechniqueDetail } from "@/data/techniques-catalog"

function SectionTitle({
  eyebrow,
  title,
  description,
}: {
  eyebrow?: string
  title: string
  description?: string
}) {
  return (
    <div className="space-y-2">
      {eyebrow ? (
        <p className="text-xs font-semibold uppercase tracking-wide text-primary">
          {eyebrow}
        </p>
      ) : null}
      <h2 className="text-2xl font-semibold tracking-tight text-slate-950">
        {title}
      </h2>
      {description ? (
        <p className="max-w-3xl text-sm leading-6 text-muted-foreground">
          {description}
        </p>
      ) : null}
    </div>
  )
}

function ComplexityBadge({ complexity }: { complexity: "low" | "medium" | "high" }) {
  const styles = {
    low: "bg-emerald-50 text-emerald-700 ring-emerald-200",
    medium: "bg-amber-50 text-amber-700 ring-amber-200",
    high: "bg-red-50 text-red-700 ring-red-200",
  }

  const labels = {
    low: "Baja",
    medium: "Media",
    high: "Alta",
  }

  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ring-1 ${styles[complexity]}`}>
      {labels[complexity]}
    </span>
  )
}

function TechniqueCard({ technique, onSelect }: { technique: TechniqueDetail; onSelect: () => void }) {
  return (
    <Card className="overflow-hidden transition hover:shadow-md">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0 flex-1">
            <CardTitle className="text-base">{technique.name}</CardTitle>
            <CardDescription className="mt-1 line-clamp-2">
              {technique.description}
            </CardDescription>
          </div>
          <ComplexityBadge complexity={technique.complexity} />
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="space-y-1 text-xs">
          <p>
            <span className="font-medium text-slate-700">Ejecución:</span>{" "}
            <span className="text-muted-foreground">{technique.execution_time_seconds}</span>
          </p>
          <p>
            <span className="font-medium text-slate-700">Ventajas:</span>{" "}
            <span className="text-muted-foreground">{technique.pros.slice(0, 2).join(", ")}</span>
          </p>
        </div>
        <Button onClick={onSelect} variant="outline" className="w-full" size="sm">
          Ver detalles
          <ChevronDown className="ml-2 h-3 w-3" />
        </Button>
      </CardContent>
    </Card>
  )
}

function TechniqueDetailModal({
  technique,
  onClose,
}: {
  technique: TechniqueDetail
  onClose: () => void
}) {
  return (
    <div className="fixed inset-0 z-50 overflow-auto bg-black/50 p-4">
      <div className="mx-auto mt-20 max-w-2xl rounded-lg bg-white shadow-xl">
        <div className="border-b bg-slate-50 p-6">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h3 className="text-xl font-semibold text-slate-950">{technique.name}</h3>
              <p className="mt-1 text-sm text-muted-foreground">{technique.description}</p>
            </div>
            <button
              onClick={onClose}
              className="text-slate-500 hover:text-slate-700"
              aria-label="Cerrar"
            >
              ✕
            </button>
          </div>
        </div>

        <div className="space-y-6 p-6">
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <h4 className="text-sm font-semibold text-slate-700">Complejidad</h4>
              <div className="mt-2">
                <ComplexityBadge complexity={technique.complexity} />
              </div>
            </div>
            <div>
              <h4 className="text-sm font-semibold text-slate-700">Tiempo de ejecución</h4>
              <p className="mt-2 text-sm text-muted-foreground">{technique.execution_time_seconds}</p>
            </div>
            <div>
              <h4 className="text-sm font-semibold text-slate-700">Entrada</h4>
              <p className="mt-2 text-sm text-muted-foreground capitalize">{technique.suitable_for_input}</p>
            </div>
            <div>
              <h4 className="text-sm font-semibold text-slate-700">Salida</h4>
              <p className="mt-2 text-sm text-muted-foreground capitalize">{technique.suitable_for_output}</p>
            </div>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-slate-700">Modelo Matemático</h4>
            <div className="mt-2 rounded-lg bg-slate-50 p-3 font-mono text-xs text-muted-foreground">
              {technique.mathematical_model}
            </div>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-slate-700">Parámetros</h4>
            <ul className="mt-2 space-y-1 text-sm">
              {Object.entries(technique.parameters).map(([key, value]) => (
                <li key={key} className="text-muted-foreground">
                  <span className="font-medium text-slate-700">{key}:</span> {value}
                </li>
              ))}
            </ul>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-slate-700">Condiciones de uso</h4>
            <div className="mt-2 whitespace-pre-wrap text-xs leading-5 text-muted-foreground">
              {technique.conditions_of_use}
            </div>
          </div>

          <div className="grid gap-3 md:grid-cols-2">
            <div>
              <h4 className="text-sm font-semibold text-slate-700">Ventajas</h4>
              <ul className="mt-2 space-y-1 text-xs text-muted-foreground">
                {technique.pros.map((pro, i) => (
                  <li key={i} className="flex gap-2">
                    <span className="mt-1 text-emerald-600">✓</span>
                    <span>{pro}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h4 className="text-sm font-semibold text-slate-700">Desventajas</h4>
              <ul className="mt-2 space-y-1 text-xs text-muted-foreground">
                {technique.cons.map((con, i) => (
                  <li key={i} className="flex gap-2">
                    <span className="mt-1 text-red-600">✗</span>
                    <span>{con}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div>
            <h4 className="text-sm font-semibold text-slate-700">Referencia</h4>
            <p className="mt-2 text-xs leading-5 text-muted-foreground italic">{technique.reference}</p>
          </div>
        </div>

        <div className="border-t bg-slate-50 p-6">
          <Button onClick={onClose} variant="outline" className="w-full">
            Cerrar
          </Button>
        </div>
      </div>
    </div>
  )
}

function CategoryCard({ categoryKey }: { categoryKey: CategoryKey }) {
  const label = categoryLabels[categoryKey]
  const techniques = categoriesByType[categoryKey]
  const [selectedTechnique, setSelectedTechnique] = useState<TechniqueDetail | null>(null)
  const iconMap = {
    TrendingUp,
    Layers,
    Grid3x3,
    Tags,
  } as const
  const IconComponent = iconMap[label.icon as keyof typeof iconMap]

  return (
    <>
      <Card className="overflow-hidden">
        <CardHeader className="border-b bg-gradient-to-br from-slate-50 to-slate-100">
          <div className="flex items-start gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
              <IconComponent className="h-5 w-5 text-primary" />
            </div>
            <div>
              <CardTitle className="text-lg">{label.label}</CardTitle>
              <CardDescription className="mt-1">{label.description}</CardDescription>
            </div>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="grid gap-4 p-6 sm:grid-cols-2 lg:grid-cols-1 xl:grid-cols-2">
            {techniques.map((technique) => (
              <TechniqueCard
                key={technique.id}
                technique={technique}
                onSelect={() => setSelectedTechnique(technique)}
              />
            ))}
          </div>
        </CardContent>
      </Card>
      {selectedTechnique && (
        <TechniqueDetailModal
          technique={selectedTechnique}
          onClose={() => setSelectedTechnique(null)}
        />
      )}
    </>
  )
}

export function TechniquesView() {
  const categories: CategoryKey[] = [
    "numerical->numerical",
    "numerical->categorical",
    "categorical->numerical",
    "categorical->categorical",
  ]

  return (
    <section className="space-y-8">
      <SectionTitle
        eyebrow="TÉCNICAS"
        title="Catálogo de Técnicas de Selección"
        description="Explora todas las técnicas de selección de variables disponibles, organizadas por tipo de entrada y salida de datos."
      />

      <div className="grid gap-6 lg:grid-cols-2">
        {categories.map((categoryKey) => (
          <CategoryCard key={categoryKey} categoryKey={categoryKey} />
        ))}
      </div>
    </section>
  )
}

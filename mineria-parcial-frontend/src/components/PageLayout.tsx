import { ReactNode } from "react"
import { Card, CardContent } from "@/components/ui/card"

interface PageLayoutProps {
  title: string
  description?: string
  eyebrow?: string
  icon?: ReactNode
  actions?: ReactNode
  children: ReactNode
}

export function PageLayout({
  title,
  description,
  eyebrow,
  icon,
  actions,
  children,
}: PageLayoutProps) {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0 flex-1">
          {eyebrow && (
            <p className="text-xs font-semibold uppercase tracking-wide bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent mb-2">
              {eyebrow}
            </p>
          )}
          <div className="flex items-center gap-4">
            {icon && <div className="text-white/90 flex-shrink-0">{icon}</div>}
            <div className="min-w-0">
              <h1 className="text-4xl font-bold tracking-tight text-white">{title}</h1>
              {description && (
                <p className="mt-2 text-sm text-slate-300">{description}</p>
              )}
            </div>
          </div>
        </div>
        {actions && <div className="flex gap-2 flex-shrink-0">{actions}</div>}
      </div>

      {/* Content */}
      <div className="grid gap-6">
        {children}
      </div>
    </div>
  )
}

export function PageContentCard({
  title,
  description,
  children,
  footer,
}: {
  title?: string
  description?: string
  children: ReactNode
  footer?: ReactNode
}) {
  return (
    <Card className="border-slate-700/50 shadow-lg hover:shadow-xl transition bg-slate-800/50 backdrop-blur-sm">
      {(title || description) && (
        <div className="border-b border-slate-700/50 bg-gradient-to-r from-slate-800/50 to-slate-900/30 p-6">
          {title && <h3 className="font-semibold text-white">{title}</h3>}
          {description && <p className="mt-1 text-sm text-slate-400">{description}</p>}
        </div>
      )}
      <CardContent className="p-6">{children}</CardContent>
      {footer && (
        <div className="border-t border-slate-700/50 bg-slate-900/30 px-6 py-4">{footer}</div>
      )}
    </Card>
  )
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
}: {
  icon: React.ComponentType<{ className?: string }>
  title: string
  description: string
  action?: ReactNode
}) {
  return (
    <div className="rounded-lg border border-dashed border-slate-600/50 bg-gradient-to-b from-slate-800/30 to-slate-900/30 px-6 py-12 text-center backdrop-blur-sm">
      <div className="mx-auto mb-4 flex h-12 w-12 items-center justify-center rounded-lg bg-gradient-to-br from-slate-700/50 to-slate-600/50">
        <Icon className="h-6 w-6 text-slate-300" />
      </div>
      <h3 className="font-semibold text-white">{title}</h3>
      <p className="mt-1 text-sm text-slate-400">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}

export function StatsGrid({
  stats,
}: {
  stats: Array<{
    label: string
    value: string | number
    icon?: React.ComponentType<{ className?: string }>
    change?: string
  }>
}) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {stats.map((stat, idx) => {
        const Icon = stat.icon
        const gradients = [
          "from-blue-500 to-cyan-500",
          "from-purple-500 to-pink-500",
          "from-orange-500 to-red-500",
          "from-emerald-500 to-teal-500",
        ]
        const gradient = gradients[idx % gradients.length]
        return (
          <Card key={stat.label} className="border-slate-600/50 bg-gradient-to-br from-slate-700/60 to-slate-800/60 backdrop-blur-sm hover:shadow-lg hover:shadow-slate-900/50 transition">
            <CardContent className="p-6">
              <div className="flex items-center justify-between gap-4">
                <div className="min-w-0">
                  <p className="text-xs font-medium uppercase tracking-wide text-slate-300">
                    {stat.label}
                  </p>
                  <p className="mt-2 text-3xl font-bold text-white">{stat.value}</p>
                  {stat.change && (
                    <p className="mt-1 text-xs text-emerald-300">{stat.change}</p>
                  )}
                </div>
                {Icon && (
                  <div className={`flex h-14 w-14 flex-shrink-0 items-center justify-center rounded-lg bg-gradient-to-br ${gradient} shadow-lg`}>
                    <Icon className="h-7 w-7 text-white" />
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}

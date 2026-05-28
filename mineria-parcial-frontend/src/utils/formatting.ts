export function formatNumber(value: number | undefined, digits = 2) {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return "-"
  }

  return new Intl.NumberFormat("es-PE", {
    maximumFractionDigits: digits,
  }).format(value)
}

export function formatPercent(value: number | undefined) {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return "-"
  }

  return `${formatNumber(value * 100, 1)}%`
}

export function formatDate(value: string | undefined) {
  if (!value) {
    return "-"
  }

  return new Intl.DateTimeFormat("es-PE", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value))
}

export function formatDuration(seconds: number | undefined) {
  if (typeof seconds !== "number") {
    return "-"
  }

  if (seconds < 60) {
    return `${formatNumber(seconds, 1)} s`
  }

  return `${formatNumber(seconds / 60, 1)} min`
}

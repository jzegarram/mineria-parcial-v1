const MAX_FILE_SIZE_MB = 100

export function validateCsvFile(file: File | null) {
  if (!file) {
    return "Selecciona un archivo CSV."
  }

  const isCsv =
    file.name.toLowerCase().endsWith(".csv") ||
    file.type === "text/csv" ||
    file.type === "application/vnd.ms-excel"

  if (!isCsv) {
    return "El archivo debe tener formato CSV."
  }

  if (file.size > MAX_FILE_SIZE_MB * 1024 * 1024) {
    return `El archivo no debe superar ${MAX_FILE_SIZE_MB} MB.`
  }

  return null
}

export function parseParameters(value: string) {
  const trimmed = value.trim()

  if (!trimmed) {
    return null
  }

  try {
    const parsed = JSON.parse(trimmed) as Record<string, unknown>

    if (!parsed || Array.isArray(parsed) || typeof parsed !== "object") {
      return { error: "Los parámetros deben ser un objeto JSON." }
    }

    return { value: parsed }
  } catch {
    return { error: "JSON inválido en parámetros opcionales." }
  }
}

import { type FeatureRank } from "@/services/api"

interface FeatureRankingTableProps {
  ranking: FeatureRank[]
  scoreType: string
}

export function FeatureRankingTable({ ranking, scoreType }: FeatureRankingTableProps) {
  const getScoreTypeLabel = (type: string): string => {
    const labels: Record<string, string> = {
      coefficient: "Coeficiente",
      ranking: "Ranking",
      importance: "Importancia",
      gain: "Ganancia",
      information: "Información Mutua",
      correlation: "Correlación",
      relevance: "Relevancia",
      statistic: "Estadístico",
    }
    return labels[type] || type
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-700 bg-slate-800/50">
      <table className="w-full text-sm">
        <thead className="bg-slate-900">
          <tr>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Rank</th>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Feature</th>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Raw Score</th>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">{getScoreTypeLabel(scoreType)}</th>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Relevancia</th>
            <th className="px-4 py-3 text-center font-semibold text-slate-300">Seleccionado</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-700">
          {ranking.map((row) => (
            <tr
              key={`${row.rank}-${row.feature}`}
              className={`transition ${
                row.selected
                  ? "bg-emerald-900/20 hover:bg-emerald-900/30"
                  : "bg-slate-800/50 hover:bg-slate-700/50"
              }`}
            >
              <td className="px-4 py-3 font-semibold text-slate-200">{row.rank}</td>
              <td className="px-4 py-3 font-medium text-slate-100">{row.feature}</td>
              <td className="px-4 py-3 text-slate-400 font-mono">{row.raw_score.toFixed(4)}</td>
              <td className="px-4 py-3 text-slate-400 font-mono">{row.normalized_score.toFixed(4)}</td>
              <td className="px-4 py-3">
                <div className="flex items-center gap-2">
                  <div className="w-full max-w-xs bg-slate-700 rounded h-2">
                    <div
                      className={`h-full rounded transition ${
                        row.selected ? "bg-emerald-500" : "bg-blue-500"
                      }`}
                      style={{ width: `${Math.min(row.normalized_score * 100, 100)}%` }}
                    />
                  </div>
                  <span className="text-xs text-slate-400 w-10 text-right">
                    {(row.normalized_score * 100).toFixed(0)}%
                  </span>
                </div>
              </td>
              <td className="px-4 py-3 text-center">
                {row.selected ? (
                  <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-emerald-600 text-white text-sm font-bold">
                    ✓
                  </span>
                ) : (
                  <span className="text-slate-500">-</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

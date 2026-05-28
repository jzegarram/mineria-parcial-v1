import { HelpCircle } from "lucide-react"
import { useState } from "react"

interface TooltipProps {
  content: string
  children?: React.ReactNode
}

export function Tooltip({ content, children }: TooltipProps) {
  const [visible, setVisible] = useState(false)

  return (
    <div className="relative inline-block">
      <button
        onMouseEnter={() => setVisible(true)}
        onMouseLeave={() => setVisible(false)}
        onClick={() => setVisible(!visible)}
        className="inline-flex items-center justify-center"
      >
        {children || <HelpCircle className="h-4 w-4 text-slate-400 hover:text-slate-300" />}
      </button>

      {visible && (
        <div className="absolute bottom-full left-1/2 z-50 mb-2 w-48 -translate-x-1/2 transform">
          <div className="rounded-lg bg-slate-900 px-3 py-2 text-xs text-slate-200 shadow-lg border border-slate-700">
            {content}
            <div className="absolute top-full left-1/2 h-2 w-2 -translate-x-1/2 transform bg-slate-900 border-r border-b border-slate-700" />
          </div>
        </div>
      )}
    </div>
  )
}

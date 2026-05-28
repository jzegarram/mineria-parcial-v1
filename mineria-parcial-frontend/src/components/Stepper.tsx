import { CheckCircle2, Circle } from "lucide-react"

interface Step {
  id: number
  title: string
  description?: string
}

interface StepperProps {
  steps: Step[]
  currentStep: number
}

export function Stepper({ steps, currentStep }: StepperProps) {
  return (
    <div className="space-y-8">
      {steps.map((step, index) => {
        const isCompleted = currentStep > step.id
        const isCurrent = currentStep === step.id
        const isUpcoming = currentStep < step.id

        return (
          <div key={step.id} className="flex gap-6">
            {/* Circle */}
            <div className="flex flex-col items-center">
              <div
                className={`flex h-12 w-12 items-center justify-center rounded-full font-semibold text-sm transition ${
                  isCompleted
                    ? "bg-emerald-600 text-white"
                    : isCurrent
                      ? "bg-blue-600 text-white ring-2 ring-blue-400"
                      : "bg-slate-700 text-slate-400"
                }`}
              >
                {isCompleted ? (
                  <CheckCircle2 className="h-6 w-6" />
                ) : (
                  <span>{step.id}</span>
                )}
              </div>

              {/* Line to next step */}
              {index < steps.length - 1 && (
                <div
                  className={`h-12 w-1 transition ${
                    isCompleted ? "bg-emerald-600" : "bg-slate-700"
                  }`}
                />
              )}
            </div>

            {/* Content */}
            <div className="flex-1 pt-2">
              <h3
                className={`text-lg font-semibold transition ${
                  isCurrent ? "text-white" : isCompleted ? "text-emerald-400" : "text-slate-400"
                }`}
              >
                {step.title}
              </h3>
              {step.description && (
                <p className="mt-1 text-sm text-slate-400">{step.description}</p>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}

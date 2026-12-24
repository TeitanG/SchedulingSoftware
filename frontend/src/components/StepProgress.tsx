import { STEPS, type BookingStep } from "@/hooks/useBookingSelection";
import { cn } from "@/lib/utils";
import { Check } from 'lucide-react'

interface StepProgressProps {
 current: BookingStep
}

export const StepProgress = ({ current }: StepProgressProps) => {
 const currentIndex = STEPS.findIndex((s) => s.key === current)

 return (
  <ol className="flex items-start">
   {STEPS.map((s, index) => (
    <li key={s.key}
     aria-current={index === currentIndex ? 'step' : undefined}
     className={cn('flex items-start', index < STEPS.length - 1 ? 'flex-1' : 'flex-none')}>
     <div className='flex flex-col items-center'>
      <span
       className={cn(
        'flex size-8 shrink-0 items-center justify-center rounded-full border-2 text-sm',
        index < currentIndex && 'border-primary bg-primary text-primary-foreground',
        index === currentIndex && 'border-primary text-primary font-semibold',
        index > currentIndex && 'border-muted-foreground text-muted-foreground'
       )}
      >
       {index < currentIndex ? <Check className='size-4' /> : index + 1}
      </span>
      <span
       className={cn(
        'mt-1 whitespace-nowrap text-xs',
        index === currentIndex
         ? 'font-semibold'
         : 'text-muted-foreground sr-only sm:not-sr-only'
       )}
      >
       {s.label}
      </span>
     </div>
     {index < STEPS.length - 1 && (
      <div className={cn('mx-2 mt-4 h-0.5 flex-1', index < currentIndex ? 'bg-primary' : 'bg-muted-foreground/30')} />
     )}
    </li>
   ))}
  </ol>
 )
}


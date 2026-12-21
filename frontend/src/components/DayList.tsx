import { addDays, formatDay, todayIn } from "@/utils/formatTime"
import { Button } from "@/components/ui/button"


export interface DayListProps {
 timezone: string
 bookingWindowDays: number
 onSelect: (day: string) => void
}

export const DayList = ({ timezone, bookingWindowDays, onSelect }: DayListProps) => {
 const today = todayIn(timezone)

 const days: string[] = []

 for (let i = 0; i <= bookingWindowDays; i++) {
  days.push(addDays(today, i))
 }
 return (
  <div className="grid grid-cols-4 gap-2 sm:grid-cols-7">
   {days.map((day) => (
    <Button key={day} type="button"
     onClick={() => onSelect(day)}
     className="h-auto flex-col py-2">
     <span>{formatDay(day).weekday} </span>
     <span className="text-lg font-bold">{formatDay(day).dayNumber}</span>
     <span>{formatDay(day).month}</span>
    </Button>
   ))}
  </div>
 )
}
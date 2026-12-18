import { addDays, todayIn } from "../utils/formatTime"


export interface DayListProps {
 timezone: string
 bookingWndowDays: number
 onSelect: (day: string) => void
}

export const DayList = ({ timezone, bookingWndowDays: bookingWIndowDays, onSelect }: DayListProps) => {
 const today = todayIn(timezone)

 const days: string[] = []

 for (let i = 0; i <= bookingWIndowDays; i++) {
  days.push(addDays(today, i))
 }
 return (
  <ul>
   {days.map((day) => (
    <li key={day}>
     <button type="button" onClick={() => onSelect(day)}>{day}</button>
    </li>
   ))}
  </ul>
 )
}
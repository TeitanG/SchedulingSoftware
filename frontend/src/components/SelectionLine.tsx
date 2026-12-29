import type { BookingProvider, BookingService } from "@/types/booking"
import { formatDay } from "@/utils/formatTime"

interface SelectionLineProps {
 service: BookingService | null
 provider: BookingProvider | null
 day: string | null
}

export const SelectionLine = ({ service, provider, day }: SelectionLineProps) => {
 const formattedDay = day ? formatDay(day) : null
 const dayText = formattedDay ? `${formattedDay.weekday} ${formattedDay.dayNumber} ${formattedDay.month}` : null

 const parts = [service?.name, provider?.name, dayText]

 const text = parts.filter(Boolean).join(' · ')

 if (!text) return null

 return (
  <p className="text-sm text-muted-foreground">{text}</p>
 )
}


import { addDays, formatDay, todayIn } from "@/utils/formatTime"
import { Button } from "@/components/ui/button"
import { getAvailableDays } from "@/api/booking"
import { useState, useEffect } from "react"


export interface DayListProps {
 slug: string,
 serviceId: string,
 providerId: string,
 timezone: string
 bookingWindowDays: number
 onSelect: (day: string) => void
}

export const DayList = ({ slug, serviceId, providerId, timezone, bookingWindowDays, onSelect }: DayListProps) => {
 const today = todayIn(timezone)

 const [availableDays, setAvailableDays] = useState<string[] | null>(null)
 const [failed, setFailed] = useState(false)

 useEffect(() => {
  getAvailableDays(slug, serviceId, providerId)
   .then(setAvailableDays)
   .catch(() => setFailed(true))
 }, [slug, serviceId, providerId])

 if (failed) return <p>No pudimos cargar los horarios</p>
 if (!availableDays) return <p>Cargando horarios...</p>
 if (availableDays.length === 0) return <p>No hay horarios disponibles</p>


 const days: string[] = []

 for (let i = 0; i <= bookingWindowDays; i++) {
  days.push(addDays(today, i))
 }
 return (
  <div className="grid grid-cols-4 gap-2 sm:grid-cols-7">
   {days.map((day) => (
    <Button key={day} type="button"
     disabled={!availableDays.includes(day)}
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
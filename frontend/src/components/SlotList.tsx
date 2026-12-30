import { getSlots } from "@/api/booking"
import type { BookingSlot } from "@/types/booking"
import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { formatTime } from "@/utils/formatTime"

export interface SlotListProps {
 slug: string
 serviceId: string
 day: string
 providerId: string
 timezone: string
 onSelect: (slot: BookingSlot) => void
}

export const SlotList = ({ slug, serviceId, day, providerId, onSelect, timezone }: SlotListProps) => {

 const [slots, setSlots] = useState<BookingSlot[] | null>(null)
 const [failed, setFailed] = useState(false)

 useEffect(() => {
  getSlots(slug, serviceId, day, providerId)
   .then(setSlots)
   .catch(() => setFailed(true))
 }, [slug, serviceId, day, providerId])

 if (failed) return <p>No pudimos cargar los horarios</p>
 if (!slots) return <p>Cargando horarios...</p>
 if (slots.length === 0) return <p>No hay horarios disponibles</p>

 return (
  <div className="grid grid-cols-2 gap-2 min-[380px]:grid-cols-3 sm:grid-cols-4">
   {slots.map((slot) => (
    <Button key={slot.starts_at} type="button" onClick={() => onSelect(slot)} className="h-11">
     {formatTime(slot.starts_at, timezone)}
    </Button>
   ))}
  </div>
 )
}



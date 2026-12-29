import type { BookingAppointment } from "@/types/booking"
import { formatDay, formatTime } from "@/utils/formatTime"
import { Card, CardContent } from "@/components/ui/card"
import { useEffect, useRef } from "react"

interface BookingSuccessProps {
 appointment: BookingAppointment
 day: string
 timezone: string
}

export const BookingSuccess = ({ appointment, day, timezone }: BookingSuccessProps) => {
 const subtitleRef = useRef<HTMLHeadingElement>(null)

 useEffect(() => {
  subtitleRef.current?.focus()
 }, [])

 const formattedDay = formatDay(day)
 return (
  <Card className="mt-15">
   <CardContent className="flex flex-col gap-6">

    <h2 ref={subtitleRef} tabIndex={-1} className="text-lg font-semibold outline-none">¡Tu cita quedó registrada!</h2>

    <div className="rounded-lg border bg-muted/40 p-4 text-center">
     <p className="text-3xl font-bold tracking-widest">{appointment.booking_code}</p>
     <p className="text-sm text-muted-foreground">Guarda este código</p>
    </div>

    <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-3 text-sm items-baseline">

     <dt className="text-muted-foreground">Servicio</dt>
     <dd className="text-right font-medium">{appointment.service_name}</dd>

     <dt className="text-muted-foreground">Profesional</dt>
     <dd className="text-right font-medium">{appointment.provider_name}</dd>

     <dt className="text-muted-foreground">Día</dt>
     <dd className="text-right font-medium">{formattedDay.weekday} {formattedDay.dayNumber} {formattedDay.month}</dd>

     <dt className="text-muted-foreground">Hora</dt>
     <dd className="text-right font-medium">{formatTime(appointment.starts_at, timezone)}</dd>

    </dl>

   </CardContent>
  </Card >
 )
}


import type { BookingAppointment, BookingBusiness, BookingService } from "@/types/booking"
import { dayIn, formatDay, formatTime } from "@/utils/formatTime"
import { Card, CardContent } from "@/components/ui/card"
import { useEffect, useRef } from "react"
import { formatPrice } from "@/utils/formatPrice"
import { Button } from "@/components/ui/button"

interface BookingSuccessProps {
 appointment: BookingAppointment
 business: BookingBusiness
 service: BookingService
 onReset: () => void
}

export const BookingSuccess = ({ appointment,  business, service, onReset }: BookingSuccessProps) => {
 const subtitleRef = useRef<HTMLHeadingElement>(null)

 useEffect(() => {
  subtitleRef.current?.focus()
 }, [])

 const formattedDay = formatDay(dayIn(appointment.starts_at, business.timezone))
 return (
  <Card className="mt-15">
   <CardContent className="flex flex-col gap-6">

    <h2 ref={subtitleRef} tabIndex={-1} className="text-lg font-semibold outline-none">¡Tu cita quedó reservada!</h2>

    <div className="rounded-lg border bg-muted/40 p-4 text-center">
     <p className="text-3xl font-bold tracking-widest">{appointment.booking_code}</p>
     <p className="text-sm text-muted-foreground">Guarda este código</p>
    </div>

    <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-3 text-sm items-baseline">

     <dt className="text-muted-foreground">Negocio</dt>
     <dd className="text-right font-medium"> {business.name}</dd>

     {business.address && (
      <>
       <dt className="text-muted-foreground">Dirección</dt>
       <dd className="text-right font-medium">{business.address}</dd>
      </>
     )}

     <dt className="text-muted-foreground">Servicio</dt>
     <dd className="text-right font-medium">{appointment.service_name}</dd>

     <dt className="text-muted-foreground">Profesional</dt>
     <dd className="text-right font-medium">{appointment.provider_name}</dd>

     <dt className="text-muted-foreground">Día</dt>
     <dd className="text-right font-medium">{formattedDay.weekday} {formattedDay.dayNumber} {formattedDay.month}</dd>

     <dt className="text-muted-foreground">Hora</dt>
     <dd className="text-right font-medium">{formatTime(appointment.starts_at, business.timezone)}</dd>

     <dt className="text-muted-foreground">Precio</dt>
     <dd className="text-right font-semibold">{formatPrice(service.price_amount, business.currency)}</dd>
    </dl>

    <Button type="button" variant='outline' onClick={onReset} className='h-11'>Reservar otra cita</Button>

   </CardContent>
  </Card >
 )
}


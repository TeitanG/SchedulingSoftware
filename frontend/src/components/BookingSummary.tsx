import type { BookingProvider, BookingService, BookingSlot, Currency } from "@/types/booking"
import { formatPrice } from "@/utils/formatPrice"
import { formatDay, formatTime } from "@/utils/formatTime"

interface BookingSummaryProps {
 service: BookingService
 provider: BookingProvider
 day: string
 slot: BookingSlot
 currency: Currency
 timezone: string
 // onSelect: (appointment: BookingAppointment) => void
}

export const BookingSummary = ({ service, provider, day, slot, currency, timezone }: BookingSummaryProps) => {
 const formattedDay = formatDay(day)
 return (
  <section>
   <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-3 text-sm items-baseline">

    <dt className="text-muted-foreground">Servicio</dt>
    <dd className="text-right font-medium">{service.name}</dd>

    <dt className="text-muted-foreground">Profesional</dt>
    <dd className="text-right font-medium">{provider.name}</dd>

    <dt className="text-muted-foreground">Día</dt>
    <dd className="text-right font-medium">
     {formattedDay.weekday} {formattedDay.dayNumber} {formattedDay.month}
    </dd >

    <dt className="text-muted-foreground">Hora</dt>
    <dd className="text-right font-medium">
     {formatTime(slot.starts_at, timezone)}  –  {formatTime(slot.ends_at, timezone)}
    </dd>

    <dt className="text-muted-foreground">Duración</dt>
    <dd className="text-right font-medium">{service.duration} minutos</dd>

    <div className="col-span-2 grid grid-cols-subgrid border-t pt-3">

     <dt className="text-muted-foreground">Precio</dt>
     <dd className="text-right font-semibold">
      {formatPrice(service.price_amount, currency)}
     </dd>
    </div>
   </dl>  
  </section>
 )
}


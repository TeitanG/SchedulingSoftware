import { useEffect, useState } from "react";
import { getServices } from "../api/booking";
import type { BookingService, Currency } from "../types/booking";
import { formatPrice } from "../utils/formatPrice";
import { Button } from "./ui/button";


interface ServiceListProps {
 slug: string
 currency: Currency
 onSelect: (service: BookingService) => void
}

export function ServiceList({ slug, currency, onSelect }: ServiceListProps) {

 const [services, setServices] = useState<BookingService[] | null>(null)
 const [failed, setFailed] = useState(false)

 useEffect(() => {
  getServices(slug)
   .then(setServices)
   .catch(() => setFailed(true))
 }, [slug])

 if (failed) return <p>No pudimos cargar los servicios.</p>
 if (!services) return <p>Cargando servicios...</p>
 if (services.length === 0) return <p>No hay servicios para mostrar</p>

 return (
  <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
   {services.map((service) => (
    <li key={service.id}>
     <Button type="button"
      onClick={() => onSelect(service)}
      className="h-auto w-full justify-between px-4 py-3 text-left transition hover:-translate-y-0.5 hover:shadow-md focus-visible:-translate-y-0.5 focus-visible:shadow-md motion-reduce:transition-none"
     >
      <span className="text-base font-semibold">{service.name}</span>
      <span className="flex flex-col items-end text-sm">
       <span>{service.duration} min</span>
       <span className="">{formatPrice(service.price_amount, currency)}</span>
      </span>
     </Button>
    </li>
   ))}
  </ul>
 )
}
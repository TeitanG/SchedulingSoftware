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
  <ul>
   {services.map((service) => (
    <li key={service.id} >
     <Button type="button" onClick={() => onSelect(service)}>
      {service.name} · {service.duration} min · {formatPrice(service.price_amount, currency)}
     </Button>
    </li>
   ))}
  </ul>
 )
}
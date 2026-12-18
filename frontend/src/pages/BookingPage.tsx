import { useEffect, useState } from "react"
import type { BookingProvider, BookingBusiness, BookingService } from "../types/booking"
import { getBusiness } from "../api/booking"
import { ServiceList } from "../components/ServiceList"
import { useParams } from "react-router"
import ProviderList from "../components/ProviderList"
import { DayList } from "../components/DayList"


export function BookingPage() {
 const { slug } = useParams()
 const [business, setBusiness] = useState<BookingBusiness | null>(null)
 const [failed, setFailed] = useState(false)
 const [selectedService, setSelectedService] = useState<BookingService | null>(null)
 const [selectedProvider, setSelectedProvider] = useState<BookingProvider | null>(null)

 function handleSelectService(service: BookingService) {
  setSelectedService(service)
  setSelectedProvider(null)
 }

 useEffect(() => {
  if (!slug) return
  getBusiness(slug)
   .then(setBusiness)
   .catch(() => setFailed(true))
 }, [slug])

 if (!slug) {
  return <p>Enviar un slug válido</p>
 }

 if (failed) return <p>No pudimos cargar el negocio.</p>
 if (!business) return <p>Cargando...</p>

 return (
  <>
   <h1>{business.name}</h1>
   <p>Teléfono: {business.phone_number} </p>
   {business.address && <p>Dirección: {business.address}</p>}
   <ServiceList slug={slug} currency={business.currency} onSelect={handleSelectService} />
   {selectedService && <p>Elegiste: {selectedService.name} </p>}
   {selectedService && (
    <ProviderList
     key={selectedService.id}
     slug={slug}
     serviceId={selectedService.id}
     onSelect={setSelectedProvider} />
   )}
   {selectedProvider && <p>Con: {selectedProvider.name}</p>}
   {selectedProvider && (
    <DayList
     timezone={business.timezone}
     bookingWndowDays={business.booking_window_days}
     onSelect={(day) => console.log(day)} />
   )}
  </>
 )

}
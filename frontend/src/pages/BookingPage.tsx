import { useEffect, useState } from "react"
import type { BookingProvider, BookingBusiness, BookingService, BookingSlot } from "../types/booking"
import { getBusiness } from "@/api/booking"
import { ServiceList } from "@/components/ServiceList"
import { useParams } from "react-router"
import { DayList } from "@/components/DayList"
import { ApiError } from "@/api/errors"
import { NotFoundPage } from "@/pages/NotFoundPage"
import { BookingPageSkeleton } from "@/components/BookingPageSkeleton"
import { ProviderList } from "@/components/ProviderList"
import { SlotList } from "@/components/SlotList"
import { formatTime } from "@/utils/formatTime"


export function BookingPage() {
 const { slug } = useParams()
 const [business, setBusiness] = useState<BookingBusiness | null>(null)
 const [failed, setFailed] = useState(false)
 const [selectedService, setSelectedService] = useState<BookingService | null>(null)
 const [selectedProvider, setSelectedProvider] = useState<BookingProvider | null>(null)
 const [notFound, setNotFound] = useState(false)
 const [selectedDay, setSelectedDay] = useState<string | null>(null)
 const [selectedSlot, setSelectedSlot] = useState<BookingSlot | null>(null)


 function handleSelectService(service: BookingService) {
  setSelectedService(service)
  setSelectedProvider(null)
 }

 useEffect(() => {
  if (!slug) return
  getBusiness(slug)
   .then(setBusiness)
   .catch((error) => {
    if (error instanceof ApiError && error.status === 404) {
     setNotFound(true)
    } else {
     setFailed(true)
    }
   })
 }, [slug])

 if (!slug) {
  return <p>Enviar un slug válido</p>
 }

 if (notFound) return <NotFoundPage />
 if (failed) return <p>No pudimos cargar el negocio. Inténtalo de nuevo en unos minutos</p>
 if (!business) return <BookingPageSkeleton />

 return (
  <>
   <h1 className="text-2xl font-bold">{business.name}</h1>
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
     bookingWindowDays={business.booking_window_days}
     onSelect={setSelectedDay} />
   )}
   {selectedService && selectedProvider && selectedDay && (
    <SlotList
     key={`${selectedProvider.id}-${selectedDay}`}
     slug={slug}
     timezone={business.timezone}
     day={selectedDay}
     onSelect={setSelectedSlot}
     providerId={selectedProvider.id}
     serviceId={selectedService.id}
    />
   )}
   {selectedSlot && (
    <p>Hora elegida: {formatTime(selectedSlot.starts_at, business.timezone)} </p>
   )}
  </>
 )

}
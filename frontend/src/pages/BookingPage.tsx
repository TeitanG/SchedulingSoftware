import { BookingPageSkeleton } from '@/components/BookingPageSkeleton'
import { DayList } from '@/components/DayList'
import { ProviderList } from '@/components/ProviderList'
import { ServiceList } from '@/components/ServiceList'
import { SlotList } from '@/components/SlotList'
import { Button } from '@/components/ui/button'
import { useBusiness } from '@/hooks/useBusiness'
import { NotFoundPage } from '@/pages/NotFoundPage'
import { formatTime } from '@/utils/formatTime'
import { useParams } from 'react-router'
import { useBookingSelection } from '@/hooks/useBookingSelection'

export function BookingPage() {
 const { slug } = useParams()
 const { business, failed, notFound } = useBusiness(slug)
 const booking = useBookingSelection()
 if (!slug) {
  return <p>Enviar un slug válido</p>
 }

 if (notFound) return <NotFoundPage />
 if (failed) return <p>No pudimos cargar el negocio. Inténtalo de nuevo en unos minutos</p>
 if (!business) return <BookingPageSkeleton />

 return (
  <div className='flex flex-col gap-4'>

   <header>
    <h1 className='text-2xl font-bold'>{business.name}</h1>
    <p className='text-sm text-muted-foreground'>Teléfono: {business.phone_number} </p>
    {business.address && <p className='text-sm text-muted-foreground'>Dirección: {business.address}</p>}
    <p>Paso: {booking.step} </p>
   </header>

   {booking.step === 'service' && (
    <section>
     <h2 className='mb-3 text-lg font-semibold'>Elige un servicio</h2>
     <ServiceList slug={slug} currency={business.currency} onSelect={booking.handleSelectService} />
    </section>
   )}

   {booking.step === 'provider' && booking.selectedService && (
    <section>
     <h2 className='mb-3 text-lg font-semibold'>Elige un profesional</h2>
     <ProviderList
      key={booking.selectedService.id}
      slug={slug}
      serviceId={booking.selectedService.id}
      onSelect={booking.selectProvider} />
    </section>
   )}

   {booking.step === 'day' && (
    <section>
     <h2 className='mb-3 text-lg font-semibold'>Elige un día</h2>
     <DayList
      timezone={business.timezone}
      bookingWindowDays={business.booking_window_days}
      onSelect={booking.selectDay} />
    </section>
   )}

   {booking.step === 'slot' && booking.selectedProvider && booking.selectedDay && booking.selectedService && (
    <section>
     <h2 className='mb-3 text-lg font-semibold'>Elige una hora</h2>
     <SlotList
      key={`${booking.selectedProvider.id}-${booking.selectedDay}`}
      slug={slug}
      timezone={business.timezone}
      day={booking.selectedDay}
      onSelect={booking.selectslot}
      providerId={booking.selectedProvider.id}
      serviceId={booking.selectedService.id}
     />
    </section>
   )}

   {booking.step === 'confirm' && booking.selectedSlot && (
    <p>Hora elegida: {formatTime(booking.selectedSlot.starts_at, business.timezone)} </p>
   )}

   {booking.step !== 'service' && (
    <Button type='button' variant='outline' onClick={booking.handleBack}>Atrás</Button>
   )}
  </div>

 )
}
import { BookingPageSkeleton } from '@/components/BookingPageSkeleton'
import { DayList } from '@/components/DayList'
import { ProviderList } from '@/components/ProviderList'
import { ServiceList } from '@/components/ServiceList'
import { SlotList } from '@/components/SlotList'
import { Button } from '@/components/ui/button'
import { useBusiness } from '@/hooks/useBusiness'
import { NotFoundPage } from '@/pages/NotFoundPage'
import { useParams } from 'react-router'
import { useBookingSelection } from '@/hooks/useBookingSelection'
import { StepProgress } from '@/components/StepProgress'
import { Card, CardContent } from '@/components/ui/card'
import { formatPhone } from '@/utils/formatPhone'
import { BookingSummary } from '@/components/BookingSummary'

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
  <div className='mt-15 flex flex-col gap-6 rounded-2xl border bg-card/40 p-6 shadow-sm'>

   <header>
    <h1 className='text-2xl font-bold'>{business.name}</h1>
    <p className='text-sm text-muted-foreground'><a href={`tel:${business.phone_number}`}>Tel: {formatPhone(business.phone_number)}</a> </p>
    {business.address && <p className='text-sm text-muted-foreground'>Dirección: {business.address}</p>}

   </header>

   <StepProgress current={booking.step} />

   <Card>
    <CardContent className='flex flex-col gap-4'>

     {booking.step === 'service' && (
      <section>
       <h2 className='mb-3 text-lg font-semibold'>Elige un servicio</h2>
       <ServiceList slug={slug} currency={business.currency} onSelect={booking.selectService} />
      </section>
     )}

     {booking.step === 'provider' && booking.selectedService && (
      <section>
       <h2 className='mb-3 text-lg font-semibold'>Elige un profesional</h2>
       <ProviderList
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
        slug={slug}
        timezone={business.timezone}
        day={booking.selectedDay}
        onSelect={booking.selectSlot}
        providerId={booking.selectedProvider.id}
        serviceId={booking.selectedService.id}
       />
      </section>
     )}

     {booking.step === 'confirm' && booking.selectedProvider && booking.selectedDay && booking.selectedService && booking.selectedSlot && (
      <BookingSummary
       currency={business.currency}
       day={booking.selectedDay}
       provider={booking.selectedProvider}
       service={booking.selectedService}
       slot={booking.selectedSlot}
       timezone={business.timezone}
      />
     )}
     {booking.step !== 'service' && (
      <Button type='button' variant='outline' onClick={booking.back}>Atrás</Button>
     )}
    </CardContent>
   </Card>
  </div>

 )
}
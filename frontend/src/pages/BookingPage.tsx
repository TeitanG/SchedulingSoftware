import { BookingPageSkeleton } from '@/components/BookingPageSkeleton'
import { DayList } from '@/components/DayList'
import { ProviderList } from '@/components/ProviderList'
import { ServiceList } from '@/components/ServiceList'
import { SlotList } from '@/components/SlotList'
import { Button } from '@/components/ui/button'
import { useBusiness } from '@/hooks/useBusiness'
import { NotFoundPage } from '@/pages/NotFoundPage'
import { useParams } from 'react-router'
import { useBookingSelection, type BookingStep } from '@/hooks/useBookingSelection'
import { StepProgress } from '@/components/StepProgress'
import { Card, CardContent } from '@/components/ui/card'
import { formatPhone } from '@/utils/formatPhone'
import { BookingSummary } from '@/components/BookingSummary'
import { SelectionLine } from '@/components/SelectionLine'
import { useEffect, useRef } from 'react'
import { LoginForm } from '@/components/LoginForm'
import { createAppointment, getConsent } from '@/api/booking'
import { ApiError } from '@/api/errors'
import { Label } from '@/components/ui/label'
import { BookingSuccess } from '@/components/BookingSuccess'
import { RegisterForm } from '@/components/RegisterForm'


const STEP_TITLES: Record<BookingStep, string> = {
 service: 'Elige un servicio',
 provider: 'Elige un profesional',
 day: 'Elige un día',
 slot: 'Elige una hora',
 confirm: "Revisa tu cita"
}

const SLOT_TAKEN_ERRORS = ['This time is not available', 'No capacity available']

export function BookingPage() {
 const { slug } = useParams()
 const { business, failed, notFound } = useBusiness(slug)
 const booking = useBookingSelection()
 const titleRef = useRef<HTMLHeadingElement>(null)
 const previousStep = useRef(booking.step)

 const handleLogin = async (newToken: string) => {
  if (!slug) return
  try {
   booking.changeConsentRequired(await getConsent(slug, newToken))

  } catch {
   booking.changeConsentRequired(true)
  }

  booking.selectToken(newToken)
  booking.changeRegistering(false)
  booking.showConfirmError(null)
  titleRef.current?.focus()
 }

 useEffect(() => {
  if (previousStep.current === booking.step) return

  previousStep.current = booking.step
  titleRef.current?.focus()
 }, [booking.step])

 if (!slug) {
  return <p>Enviar un slug válido</p>
 }

 if (notFound) return <NotFoundPage />
 if (failed) return <p>No pudimos cargar el negocio. Inténtalo de nuevo en unos minutos</p>
 if (!business) return <BookingPageSkeleton />

 const handleConfirm = async () => {
  const { selectedService, selectedProvider, selectedSlot } = booking

  if (!booking.token || !selectedService || !selectedProvider || !selectedSlot) return

  booking.showConfirmError(null)

  try {
   booking.changeConfirming(true)
   const created = await createAppointment(slug, booking.token, {
    provider_id: selectedProvider.id,
    service_id: selectedService.id,
    starts_at: selectedSlot.starts_at,
    consent: booking.consent
   })
   booking.saveAppointment(created)
   booking.changeConsentRequired(false)
  } catch (err) {
   if (err instanceof ApiError && err.status === 401) {
    booking.selectToken(null)
    booking.showConfirmError('Tu sesión expiró. Inicia sesión de nuevo')
   } else if (err instanceof ApiError && err.detail && SLOT_TAKEN_ERRORS.includes(err.detail)) {
    booking.back()
    booking.showConfirmError('Esa hora ya no está disponible. Elige otra')
   } else if (err instanceof ApiError && err.status === 409) {
    booking.showConfirmError('No pudimos confirmar la cita. Comunícate con el negocio')
   }
   else {
    booking.showConfirmError('No pudimos confirmar la cita. Inténtalo de nuevo')
   }
  } finally {
   booking.changeConfirming(false)
  }
 }

 if (booking.appointment && booking.selectedService) {
  return (
   <BookingSuccess
    appointment={booking.appointment}
    business={business}
    service={booking.selectedService}
    onReset={booking.reset}
   />
  )
 }

 return (
  <div className='mt-15 flex flex-col gap-6 rounded-2xl border bg-card/40 p-6 shadow-sm'>

   <header>
    <h1 className='text-2xl font-bold'>{business.name}</h1>
    <p className='text-sm text-muted-foreground'><a href={`tel:${business.phone_number}`}>Tel: {formatPhone(business.phone_number)}</a> </p>
    {business.address && <p className='text-sm text-muted-foreground'>Dirección: {business.address}</p>}

   </header>

   <StepProgress current={booking.step} />
   {booking.step !== 'confirm' &&
    <SelectionLine day={booking.selectedDay} provider={booking.selectedProvider} service={booking.selectedService} />
   }

   <Card>
    <CardContent className='flex flex-col gap-4'>
     <h2 ref={titleRef} tabIndex={-1} className='text-lg font-semibold outline-none'>{STEP_TITLES[booking.step]}</h2>
     {booking.confirmError && <p role='alert' className='text-sm text-destructive'>{booking.confirmError}</p>}

     {booking.step === 'service' && (
      <section>
       <ServiceList slug={slug} currency={business.currency} onSelect={booking.selectService} />
      </section>
     )}

     {booking.step === 'provider' && booking.selectedService && (
      <section>
       <ProviderList
        slug={slug}
        serviceId={booking.selectedService.id}
        onSelect={booking.selectProvider} />
      </section>
     )}

     {booking.step === 'day' && booking.selectedProvider && booking.selectedService && (
      <section>
       <DayList
        providerId={booking.selectedProvider.id}
        serviceId={booking.selectedService.id}
        slug={slug}
        timezone={business.timezone}
        bookingWindowDays={business.booking_window_days}
        onSelect={booking.selectDay} />
      </section>
     )}

     {booking.step === 'slot' && booking.selectedProvider && booking.selectedDay && booking.selectedService && (
      <section>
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
      <>
       <BookingSummary
        currency={business.currency}
        day={booking.selectedDay}
        provider={booking.selectedProvider}
        service={booking.selectedService}
        slot={booking.selectedSlot}
        timezone={business.timezone}
       />
       {booking.token ? (
        <>
         {booking.consentRequired && (
          <Label className='flex items-start gap-2 text-sm' >
           <input type="checkbox"
            className='mt-0.5 size-4 accent-primary shrink-0'
            checked={booking.consent}
            onChange={(event) => booking.changeConsent(event.target.checked)}
           />
           Acepto el tratamiento de mis datos personales
          </Label>
         )}
         <Button type='button'
          className="w-full h-11"
          disabled={(booking.consentRequired && !booking.consent) || booking.confirming}
          onClick={handleConfirm}
         >{booking.confirming ? 'Reservando' : 'Reservar cita'}</Button>


        </>

       ) : <div className='flex flex-col gap-3 border-t pt-4'>
        <h3 className='font-semibold '>{booking.isRegistering ? 'Crea tu cuenta para confirmar tu cita' : "Inicia sesión para confirmar tu cita"}</h3>
        {booking.isRegistering ? <RegisterForm onLogin={handleLogin} /> : <LoginForm onLogin={handleLogin} />}
        <Button type='button' variant='link' className='h-11' onClick={() => booking.changeRegistering(!booking.isRegistering)}>
         {booking.isRegistering ? '¿Ya tienes cuenta? Inicia sesión' : '¿No tienes cuenta? Créala'}
        </Button>
       </div>
       }
      </>
     )}

     {booking.step !== 'service' && (
      <Button type='button' variant='outline'
       onClick={booking.back} className="h-11"
       disabled={booking.confirming}
      >
       Atrás
      </Button>
     )}
    </CardContent>
   </Card>
  </div>

 )
}
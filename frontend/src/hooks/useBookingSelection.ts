import type { BookingService, BookingProvider, BookingSlot, BookingAppointment } from "@/types/booking"
import { useState } from "react"

export type BookingStep = 'service' | 'provider' | 'day' | 'slot' | 'confirm'


export const STEPS: { key: BookingStep; label: string }[] = [
 { key: 'service', label: 'Servicio' },
 { key: 'provider', label: 'Profesional' },
 { key: 'day', label: 'Día' },
 { key: 'slot', label: 'Hora' },
 { key: 'confirm', label: 'Confirmar' },
]

export function getStep(
 service: BookingService | null,
 provider: BookingProvider | null,
 day: string | null,
 slot: BookingSlot | null
): BookingStep {
 if (!service) return 'service'
 if (!provider) return 'provider'
 if (!day) return 'day'
 if (!slot) return 'slot'
 return 'confirm'
}

export const useBookingSelection = () => {

 const [selectedService, setSelectedService] = useState<BookingService | null>(null)
 const [selectedProvider, setSelectedProvider] = useState<BookingProvider | null>(null)
 const [selectedDay, setSelectedDay] = useState<string | null>(null)
 const [selectedSlot, setSelectedSlot] = useState<BookingSlot | null>(null)
 const [token, setToken] = useState<string | null>(null)
 const [appointment, setAppointment] = useState<BookingAppointment | null>(null)
 const [confirmError, setConfirmError] = useState<string | null>(null)
 const [consent, setConsent] = useState<boolean>(false)
 const [confirming, setConfirming] = useState<boolean>(false)
 const [isRegistering, setIsRegistering] = useState(false)
 const [consentRequired, setConsentRequired] = useState(true)


 const step = getStep(selectedService, selectedProvider, selectedDay, selectedSlot)

 function back() {
  switch (step) {
   case 'provider':
    setSelectedService(null)
    break

   case 'day':
    setSelectedProvider(null)
    break

   case 'slot':
    setSelectedDay(null)
    setConfirmError(null)
    break

   case 'confirm':
    setSelectedSlot(null)
    setConfirmError(null)
    break
  }
 }

 function reset() {
  setSelectedService(null)
  setSelectedProvider(null)
  setSelectedDay(null)
  setSelectedSlot(null)
  setAppointment(null)
  setConfirmError(null)
  setConsent(false)
 }

 function selectService(service: BookingService) {
  setSelectedService(service)
 }

 function selectDay(day: string) {
  setSelectedDay(day)
 }

 function selectSlot(slot: BookingSlot) {
  setSelectedSlot(slot)
  setConfirmError(null)
 }
 function selectProvider(provider: BookingProvider) {
  setSelectedProvider(provider)
 }
 function selectToken(token: string | null) {
  setToken(token)
 }
 function saveAppointment(appointment: BookingAppointment) {
  setAppointment(appointment)
 }
 function showConfirmError(confirmError: string | null) {
  setConfirmError(confirmError)
 }
 function changeConsent(consent: boolean) {
  setConsent(consent)
 }
 function changeConfirming(confirm: boolean) {
  setConfirming(confirm)
 }
 function changeRegistering(registering: boolean) {
  setIsRegistering(registering)
 }
 function changeConsentRequired(consent: boolean) {
  setConsentRequired(consent)
 }




 return {
  appointment,
  back,
  changeConfirming,
  changeConsent,
  changeConsentRequired,
  changeRegistering,
  confirmError,
  confirming,
  consent,
  consentRequired,
  isRegistering,
  reset,
  saveAppointment,
  selectDay,
  selectedDay,
  selectedProvider,
  selectedService,
  selectedSlot,
  selectProvider,
  selectService,
  selectSlot,
  selectToken,
  showConfirmError,
  step,
  token,
 }
}





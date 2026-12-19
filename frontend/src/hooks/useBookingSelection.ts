import type { BookingService, BookingProvider, BookingSlot } from "@/types/booking"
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
    break

   case 'confirm':
    setSelectedSlot(null)
    break
  }
 }

 function selectService(service: BookingService) {
  setSelectedService(service)
 }

 function selectDay(day: string) {
  setSelectedDay(day)
 }

 function selectSlot(slot: BookingSlot) {
  setSelectedSlot(slot)
 }
 function selectProvider(provider: BookingProvider) {
  setSelectedProvider(provider)
 }

 return {
  selectedDay,
  selectedProvider,
  selectedService,
  selectedSlot,
  step,
  back,
  selectService,
  selectDay,
  selectSlot,
  selectProvider
 }
}



import type { BookingBusiness, BookingProvider, BookingService, BookingSlot } from "../types/booking";

const API_URL = import.meta.env.VITE_API_URL


export const getBusiness = async (slug: string): Promise<BookingBusiness> => {

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}`)
 if (!response.ok) {
  throw new Error(`Request failed: ${response.status}`)
 }
 return response.json()
}


export const getServices = async (slug: string, limit = 50, offset = 0): Promise<BookingService[]> => {

 const params = new URLSearchParams({
  limit: String(limit),
  offset: String(offset)
 })

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}/services?${params}`)

 if (!response.ok) {
  throw new Error(`Request failed: ${response.status}`)
 }
 return response.json()
}


export const getProviders = async (slug: string, serviceId: string, limit = 50, offset = 0): Promise<BookingProvider[]> => {

 const params = new URLSearchParams({
  limit: String(limit),
  offset: String(offset)
 })

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}/services/${encodeURIComponent(serviceId)}/providers?${params}`)

 if (!response.ok) {
  throw new Error(`Request failed: ${response.status}`)
 }
 return response.json()
}

export const getSlots = async (slug: string, serviceId: string, day: string, providerId: string): Promise<BookingSlot[]> => {

 const params = new URLSearchParams({
  service_id: serviceId,
  date: day,
  provider_id: providerId
 })

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}/slots?${params}`)

 if (!response.ok) {
  throw new Error(`Request failed: ${response.status}`)
 }

 return response.json()

}
import type { BookingBusiness, BookingProvider, BookingService } from "../types/booking";

const API_URL = import.meta.env.VITE_API_URL

export async function getBusiness(slug: string): Promise<BookingBusiness> {

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}`)
 if (!response.ok) {
  throw new Error(`Request failed: ${response.status}`)
 }
 return response.json()
}


export async function getServices(slug: string, limit = 50, offset = 0): Promise<BookingService[]> {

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


export async function getProviders(slug: string, serviceId: string, limit = 50, offset = 0): Promise<BookingProvider[]> {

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
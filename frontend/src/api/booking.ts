import type { BookingAppointment, BookingAppointmentCreate, BookingBusiness, BookingProvider, BookingService, BookingSlot } from "@/types/booking";
import { ApiError, toApiError } from "./errors";

const API_URL = import.meta.env.VITE_API_URL


export const getBusiness = async (slug: string): Promise<BookingBusiness> => {

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}`)
 if (!response.ok) {
  throw new ApiError(response.status)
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
  throw new ApiError(response.status)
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
  throw new ApiError(response.status)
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
  throw new ApiError(response.status)
 }

 return response.json()

}

export const createAppointment = async (
 slug: string,
 token: string,
 data: BookingAppointmentCreate): Promise<BookingAppointment> => {

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}/appointments`, {
  method: 'POST',
  headers: {
   'Content-Type': 'application/json',
   Authorization: `Bearer ${token}`
  },
  body: JSON.stringify(data)
 })

 if (!response.ok) {
  throw await toApiError(response)
 }
 return response.json()
}

export const getAvailableDays = async (
 slug: string,
 serviceId: string,
 providerId: string
): Promise<string[]> => {

 const params = new URLSearchParams({
  service_id: serviceId,
  provider_id: providerId
 })

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}/days?${params}`)
 if (!response.ok) {
  throw new ApiError(response.status)
 }
 return response.json()
}

export const getConsent = async (slug: string, token: string): Promise<boolean> => {

 const response = await fetch(`${API_URL}/book/${encodeURIComponent(slug)}/consent`, {
  headers: { Authorization: `Bearer ${token}` }
 }

 )

 if (!response.ok) {
  throw new ApiError(response.status)
 }
 return response.json()
}
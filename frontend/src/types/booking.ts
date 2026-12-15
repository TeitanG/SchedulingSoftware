
export type BusinessType = 'medical' | 'beauty' | 'logistics' | 'custom'
export type Currency = 'COP' | 'USD'
export type AppointmentStatus = 'pending' | 'confirmed' | 'completed' | 'canceled'


export interface BookingBusiness {
 name: string
 business_type: BusinessType
 address: string | null
 timezone: string
 phone_number: string
 currency: Currency
 slug: string
 booking_window_days: number
}

export interface BookingService {
 id: string
 name: string
 description: string | null
 price_amount: number
 duration: number
}


export interface BookingProvider {
 id: string
 name: string
}


export interface BookingSlot {
 starts_at: string
 ends_at: string
 provider_id: string
 provider_name: string
}


export interface BookingAppointment {
 booking_code: string
 starts_at: string
 ends_at: string
 provider_name: string
 service_name: string
 status: AppointmentStatus
 notes?: string | null
}

export interface BookingAppointmentCreate {
 provider_id: string
 service_id: string
 starts_at: string
 notes?: string | null
 consent?: boolean
}
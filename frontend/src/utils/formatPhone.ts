import { parsePhoneNumberWithError, ParseError } from 'libphonenumber-js'

export const formatPhone = (
 phone: string,

): string => {
 if (!phone.trim()) return phone

 try {
  const parsed = parsePhoneNumberWithError(phone)
  return parsed.isValid() ? parsed.formatInternational() : phone
 } catch (error) {
  if (error instanceof ParseError) {
   return phone
  }
  throw error
 }
}
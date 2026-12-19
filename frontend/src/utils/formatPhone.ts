import { parsePhoneNumberWithError } from 'libphonenumber-js'

export const formatPhone = (phone: string) => {
 return parsePhoneNumberWithError(phone).formatInternational()
}
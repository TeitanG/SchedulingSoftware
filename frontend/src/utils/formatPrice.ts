import type { Currency } from "../types/booking";

export function formatPrice(amount: number, currency: Currency): string {
 const isCop = currency === 'COP'

 return new Intl.NumberFormat('es-CO', {
  style: 'currency',
  currency,
  minimumFractionDigits: isCop ? 0 : 2,
  maximumFractionDigits: isCop ? 0 : 2,
 }).format(isCop ? amount : amount / 100)
}
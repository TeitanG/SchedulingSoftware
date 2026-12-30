
export const todayIn = (timezone: string): string => {
 const formatter = new Intl.DateTimeFormat('en-CA', { timeZone: timezone })
 return formatter.format(new Date())
}


export const addDays = (day: string, days: number): string => {

 const [year, month, date] = day.split('-').map(Number)
 const result = new Date(Date.UTC(year, (month - 1), date + days))
 return result.toISOString().slice(0, 10)

}


export const formatTime = (isoString: string, timezone: string): string => {
 const formatter = new Intl.DateTimeFormat('es-CO', {
  timeZone: timezone,
  hour: 'numeric',
  minute: '2-digit'
 })
 return formatter.format(new Date(isoString))

}

export const formatDay = (day: string) => {
 const date = new Date(day)
 const format = (options: Intl.DateTimeFormatOptions) =>
  new Intl.DateTimeFormat('es-CO', { timeZone: 'UTC', ...options }).format(date)
 return {
  weekday: format({ weekday: 'short' }),
  dayNumber: format({ day: "numeric" }),
  month: format({ month: 'short' }),
 }
}

export const dayIn = (isoString: string, timezone: string): string => {
 const formatter = new Intl.DateTimeFormat('en-CA', { timeZone: timezone })
 return formatter.format(new Date(isoString))
}
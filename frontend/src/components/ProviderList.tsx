import { useEffect, useState } from "react"
import type { BookingProvider } from "@/types/booking"
import { getProviders } from "@/api/booking"
import { Button } from "@/components/ui/button"

export interface ProviderListProps {
 slug: string
 serviceId: string
 onSelect: (provider: BookingProvider) => void
}

export const ProviderList = ({ slug, serviceId, onSelect }: ProviderListProps) => {

 const [providers, setProviders] = useState<BookingProvider[] | null>(null)
 const [failed, setFailed] = useState(false)

 useEffect(() => {
  getProviders(slug, serviceId)
   .then(setProviders)
   .catch(() => setFailed(true))
 }, [slug, serviceId])

 if (failed) return <p>No pudimos cargar los profesionales</p>
 if (!providers) return <p>Cargando profesionales...</p>
 if (providers.length === 0) return <p>No hay profesionales para mostrar</p>

 return (
  <ul className="grid grid-cols-1 gap-3 sm:grid-cols-2">
   {providers.map((provider) => (
    <li key={provider.id}>
     <Button type="button" onClick={() => onSelect(provider)}
      className="h-auto w-full justify-between px-4 py-3 text-left transition hover:-translate-y-0.5 hover:shadow-md focus-visible:-translate-y-0.5 focus-visible:shadow-md motion-reduce:transition-none"
     >
      <span className="text-base font-semibold">{provider.name}</span>
     </Button>
    </li>
   ))}
  </ul>
 )
}


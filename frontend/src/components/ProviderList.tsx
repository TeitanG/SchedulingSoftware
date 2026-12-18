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

 if (failed) return <p>No pudimos cargar los proveedores</p>
 if (!providers) return <p>Cargando proveedores...</p>
 if (providers.length === 0) return <p>No hay proveedores para mostrar</p>

 return (
  <ul>
   {providers.map((provider) => (
    <li key={provider.id}>
     <Button type="button" onClick={() => onSelect(provider)}>
      {provider.name}
     </Button>
    </li>
   ))}
  </ul>
 )
}


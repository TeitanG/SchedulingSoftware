import { getBusiness } from "@/api/booking"
import { ApiError } from "@/api/errors"
import type { BookingBusiness } from "@/types/booking"
import { useEffect, useState } from "react"

export const useBusiness = (slug: string | undefined) => {

 const [business, setBusiness] = useState<BookingBusiness | null>(null)
 const [failed, setFailed] = useState(false)
 const [notFound, setNotFound] = useState(false)

 useEffect(() => {
  if (!slug) return
  getBusiness(slug)
   .then(setBusiness)
   .catch((error) => {
    if (error instanceof ApiError && error.status === 404) {
     setNotFound(true)
    } else {
     setFailed(true)
    }
   })
 }, [slug])

 return {
  business,
  failed,
  notFound,
 }
}


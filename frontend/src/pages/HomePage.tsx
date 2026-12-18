import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import React, { useState } from "react"
import { useNavigate } from "react-router"


export const HomePage = () => {
 const [slug, setSlug] = useState("")
 const navigate = useNavigate()

 const handleSubmit = (event: React.SubmitEvent<HTMLFormElement>) => {
  event.preventDefault()
  const cleanSlug = slug.trim().toLowerCase()
  if (!cleanSlug) return
  navigate(`/book/${encodeURIComponent(cleanSlug)}`)
 }

 return (
  <section className="flex flex-col items-center text-center py-12">
   <h1 className="text-2xl font-bold mb-4" >Reserva tu cita</h1>
   <form onSubmit={handleSubmit} className="flex flex-col gap-2 w-full max-w-sm">
    <Label htmlFor="slug">Link del negocio:</Label>

    <Input
     id="slug"
     value={slug}
     onChange={(event) => setSlug(event.target.value)}
     placeholder="barberia-central" />

    <Button type="submit">Ir</Button>
   </form>
  </section>
 )

}


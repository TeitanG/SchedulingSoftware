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
  <>
   <h1>Reserva tu cita</h1>
   <form onSubmit={handleSubmit}>
    <label>
     Link del negocio:
     <input value={slug}
      onChange={(event) => setSlug(event.target.value)}
      placeholder="Barberia-Central" />
    </label>
    <button type="submit">Ir</button>
   </form>
  </>
 )

}


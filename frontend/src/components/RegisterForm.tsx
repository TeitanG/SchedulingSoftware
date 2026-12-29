import { login, register } from "@/api/auth"
import { ApiError } from "@/api/errors"
import React, { useState } from "react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"

interface RegisterFormProps {
 onLogin: (token: string) => void
}

export const RegisterForm = ({ onLogin }: RegisterFormProps) => {

 const [email, setEmail] = useState('')
 const [password, setPassword] = useState('')
 const [error, setError] = useState<string | null>(null)
 const [sending, setSending] = useState<boolean>(false)
 const [name, setName] = useState<string>('')

 const handleSubmit = async (event: React.SubmitEvent<HTMLFormElement>) => {
  event.preventDefault()
  setError(null)
  setSending(true)

  try {
   await register({ name, email, password })
   const { access_token } = await login(email, password)
   onLogin(access_token)
  } catch (err) {
   if (err instanceof ApiError && err.status === 409) {
    setError('Ya existe una cuenta con ese email. Inicia sesión')
   } else if (err instanceof ApiError && err.status === 422) {
    setError('Datos inválidos. Intenta nuevamente')
   } else {
    setError('No pudimos crear tu cuenta. Inténtalo de nuevo más tarde')
   }
  } finally {
   setSending(false)
  }
 }

 return (
  <form onSubmit={handleSubmit} className="flex flex-col gap-3">
   <Label htmlFor="name">Nombre</Label>
   <Input
    id="name"
    type="text"
    autoComplete="name"
    required
    value={name}
    onChange={(event) => setName(event.target.value)}
    className="h-11"
   />

   <Label htmlFor="email">Email</Label>
   <Input
    id="email"
    type="email"
    autoComplete='email'
    required
    value={email}
    onChange={(event) => setEmail(event.target.value)}
    className="h-11"
   />

   <Label htmlFor="password">Contraseña</Label>
   <Input
    id="password"
    type="password"
    autoComplete="new-password"
    required
    minLength={8}
    value={password}
    onChange={(event) => setPassword(event.target.value)}
    className="h-11"
   />
   <p className="text-xs text-muted-foreground">Mínimo 8 caracteres</p>

   {error && <p role="alert" className="text-sm text-destructive">{error}</p>}

   <Button type="submit" disabled={sending} className="h-11">
    {sending ? 'Creando cuenta' : 'Crear cuenta'}
   </Button>

  </form>
 )
}


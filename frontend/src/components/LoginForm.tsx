import { login } from "@/api/auth"
import { ApiError } from "@/api/errors"
import React, { useState } from "react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Label } from "@/components/ui/label"

interface LoginFormProps {
 onLogin: (token: string) => void
}

export const LoginForm = ({ onLogin }: LoginFormProps) => {

 const [email, setEmail] = useState('')
 const [password, setPassword] = useState('')
 const [error, setError] = useState<string | null>(null)
 const [sending, setSending] = useState<boolean>(false)

 const handleSubmit = async (event: React.SubmitEvent<HTMLFormElement>) => {
  event.preventDefault()
  setError(null)
  setSending(true)

  try {
   const { access_token } = await login(email, password)
   onLogin(access_token)
  } catch (err) {
   if (err instanceof ApiError && err.status === 401) {
    setError('Email o contraseña incorrectos')
   } else if (err instanceof ApiError && err.status === 403) {
    setError('Tu cuenta está inactiva')
   } else {
    setError('No pudimos iniciar sesión. Inténtalo de nuevo más tarde')
   }
  } finally {
   setSending(false)
  }
 }
 return (
  <form onSubmit={handleSubmit} className="flex flex-col gap-3">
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
    autoComplete="current-password"
    required
    value={password}
    onChange={(event) => setPassword(event.target.value)}
    className="h-11"
   />

   {error && <p role="alert" className="text-sm text-destructive">{error}</p>}

   <Button type="submit" disabled={sending} className="h-11">
    {sending ? 'Entrando' : 'Entrar'}
   </Button>

  </form>
 )
}


import type { RegisterData, TokenResponse } from "@/types/auth"
import { ApiError } from "./errors"

const API_URL = import.meta.env.VITE_API_URL


export const login = async (email: string, password: string): Promise<TokenResponse> => {
 const credentials = {
  email,
  password
 }

 const response = await fetch(`${API_URL}/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(credentials)
 })

 if (!response.ok) {
  throw new ApiError(response.status)
 }
 return response.json()
}

export const register = async (data: RegisterData): Promise<void> => {

 const response = await fetch(`${API_URL}/users/`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(data)
 })

 if (!response.ok) {
  throw new ApiError(response.status)
 }
}


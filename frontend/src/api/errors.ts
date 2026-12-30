export class ApiError extends Error {
 status: number
 detail: string | null

 constructor(status: number, detail: string | null = null) {
  super(`Request failed: ${status}, detail: ${detail}`)
  this.status = status
  this.detail = detail
 }
}

export const toApiError = async (response: Response): Promise<ApiError> => {
 const body = await response.json().catch(() => null)
 const detail = body?.detail?.Error
 return new ApiError(response.status, typeof detail === 'string' ? detail : null)
}

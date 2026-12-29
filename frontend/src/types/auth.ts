export interface TokenResponse {
 access_token: string;
 token_type: string;
}

export interface RegisterData {
 name: string;
 email: string;
 password: string
}
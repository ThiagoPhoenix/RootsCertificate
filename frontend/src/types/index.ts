export type UserRole = 'ADMIN' | 'EDITOR' | 'VIEWER'

export type EquipmentCategory = 'SAFETY' | 'NAVIGATION' | 'CLASSIFICATION' | 'OTHER'

export const CATEGORY_LABELS: Record<EquipmentCategory, string> = {
  SAFETY: 'Segurança',
  NAVIGATION: 'Navegação',
  CLASSIFICATION: 'Classificação',
  OTHER: 'Outros',
}

export interface AuthState {
  token: string | null
  userId: string | null
  userName: string | null
  role: UserRole | null
}

export interface Equipment {
  id: string
  name: string
  serial_number: string
  manufacturer: string
  location_onboard: string
  category: EquipmentCategory
  created_at: string
  updated_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user_id: string
  user_name: string
  role: UserRole
}

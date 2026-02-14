// User types
export type UserRole = 'owner' | 'admin' | 'agent' | 'backoffice';

export interface User {
  id: string;
  agency_id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

// Auth types
export interface LoginRequest {
  email: string;
  password: string;
}

export interface SignupRequest {
  agency_name: string;
  subdomain?: string;
  full_name: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user_id: string;
  agency_id: string;
  role: UserRole;
  full_name: string;
}

// Lead types
export type LeadStatus = 'new' | 'contacted' | 'quoted' | 'won' | 'lost';

export interface Lead {
  id: string;
  agency_id: string;
  created_by_user_id: string;
  assigned_to_user_id?: string;
  status: LeadStatus;
  first_name: string;
  last_name: string;
  email?: string;
  phone?: string;
  profile_data: Record<string, any>;
  notes?: string;
  created_at: string;
  updated_at: string;
}

export interface LeadCreate {
  first_name: string;
  last_name: string;
  email?: string;
  phone?: string;
  profile_data?: Record<string, any>;
  notes?: string;
  assigned_to_user_id?: string;
}

// Task types
export interface Task {
  id: string;
  lead_id: string;
  assigned_to_user_id: string;
  title: string;
  description?: string;
  due_date?: string;
  is_completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface TaskCreate {
  title: string;
  description?: string;
  due_date?: string;
  assigned_to_user_id?: string;
}

// Contract types
export interface Contract {
  id: string;
  agency_id: string;
  uploaded_by_user_id: string;
  insurance_company: string;
  product_type: string;
  file_name: string;
  file_size_bytes: number;
  mime_type: string;
  version: number;
  parent_contract_id?: string;
  effective_date_start?: string;
  effective_date_end?: string;
  notes?: string;
  is_verified: boolean;
  created_at: string;
  updated_at: string;
  download_url?: string;
}

export interface ContractTerms {
  id: string;
  contract_id: string;
  extracted_data: Record<string, any>;
  confidence_score?: number;
  reviewed_by_user_id?: string;
  reviewed_at?: string;
  created_at: string;
}

// Recommendation types
export interface RankedProduct {
  rank: number;
  contract_id: string;
  insurance_company: string;
  product_type: string;
  score: number;
  reasons: string[];
  evidence: Array<{
    quote: string;
    page: number;
    reason: string;
  }>;
}

export interface Recommendation {
  id: string;
  lead_id: string;
  ranked_products: RankedProduct[];
  lead_profile_snapshot: Record<string, any>;
  created_at: string;
}

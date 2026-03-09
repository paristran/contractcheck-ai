export interface User {
  id: string;
  email: string;
  created_at: string;
}

export interface Contract {
  id: string;
  user_id: string;
  file_name: string;
  file_size: number;
  file_url: string;
  file_hash: string;
  status: "pending" | "processing" | "completed" | "failed";
  parsed_text?: string;
  metadata?: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface Report {
  id: string;
  contract_id: string;
  user_id: string;
  risk_score: number;
  summary: string;
  risks: Risk[];
  clauses: Clause[];
  property_address: string;
  financial_terms: FinancialTerms;
  share_token?: string;
  is_shared: boolean;
  created_at: string;
}

export interface Risk {
  id: string;
  severity: "low" | "medium" | "high";
  category: string;
  title: string;
  description: string;
  recommendation: string;
}

export interface Clause {
  id: string;
  type: string;
  title: string;
  summary: string;
  original_text: string;
}

export interface FinancialTerms {
  purchase_price: number;
  deposit_amount: number;
  deposit_percentage: number;
  settlement_period: number;
  settlement_date: string;
}

export interface Payment {
  id: string;
  user_id: string;
  contract_id?: string;
  stripe_payment_intent_id: string;
  amount_cents: number;
  currency: string;
  status: "pending" | "succeeded" | "failed";
  created_at: string;
}

export interface ApiResponse<T> {
  data: T;
  message?: string;
}

export interface ApiError {
  detail: string;
  status_code: number;
}

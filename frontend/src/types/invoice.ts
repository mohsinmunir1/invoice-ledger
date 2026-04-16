export type PaymentStatus = 'paid' | 'paid_late' | 'pending' | 'overdue';

export type AgingBucket =
  | 'N/A'
  | 'current'
  | '1-30 days'
  | '31-60 days'
  | '61-90 days'
  | '90+ days';

export interface Invoice {
  invoice_id: string;
  invoice_number: string;
  customer_name: string;
  customer_email: string;
  issued_date: string;
  due_date: string;
  paid_date: string | null;
  currency: string;
  notes: string | null;
  total_line_items: number;
  subtotal: string;
  total_tax: string;
  total_amount: string;
  payment_status: PaymentStatus;
  aging_bucket: AgingBucket;
  days_since_issued: number;
}

export interface InvoiceListResponse {
  data: Invoice[];
  count: number;
}

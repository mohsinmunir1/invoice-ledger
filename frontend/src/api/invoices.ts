import type { InvoiceListResponse, PaymentStatus } from '../types/invoice';

const BASE = '/api/v1';

export async function fetchInvoices(
  status?: PaymentStatus,
): Promise<InvoiceListResponse> {
  const params = new URLSearchParams();
  if (status) params.set('status', status);

  const url = `${BASE}/invoices/${params.toString() ? `?${params}` : ''}`;
  const res = await fetch(url);

  if (!res.ok) {
    throw new Error(`Failed to fetch invoices: ${res.status}`);
  }

  return res.json();
}

import { useCallback, useEffect, useState } from 'react';
import { fetchInvoices } from '../api/invoices';
import type { Invoice, PaymentStatus } from '../types/invoice';

interface UseInvoicesResult {
  invoices: Invoice[];
  loading: boolean;
  error: string | null;
  refetch: () => void;
}

export function useInvoices(status?: PaymentStatus): UseInvoicesResult {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    fetchInvoices(status)
      .then((res) => setInvoices(res.data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [status]);

  useEffect(() => {
    load();
  }, [load]);

  return { invoices, loading, error, refetch: load };
}

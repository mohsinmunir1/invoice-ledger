import { useMemo, useState } from 'react';
import type { PaymentStatus } from '../types/invoice';
import { useInvoices } from '../hooks/useInvoices';
import { InvoiceTable } from './InvoiceTable';

const STATUS_OPTIONS: { value: PaymentStatus | ''; label: string }[] = [
  { value: '', label: 'All Statuses' },
  { value: 'paid', label: 'Paid' },
  { value: 'paid_late', label: 'Paid Late' },
  { value: 'pending', label: 'Pending' },
  { value: 'overdue', label: 'Overdue' },
];

function formatUSD(n: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(n);
}

export function InvoiceLedger() {
  const [status, setStatus] = useState<PaymentStatus | ''>('');
  const { invoices, loading, error } = useInvoices(status || undefined);

  const stats = useMemo(() => {
    const totalAmount = invoices.reduce((s, i) => s + Number(i.total_amount), 0);
    const overdueCount = invoices.filter((i) => i.payment_status === 'overdue').length;
    const overdueAmount = invoices
      .filter((i) => i.payment_status === 'overdue')
      .reduce((s, i) => s + Number(i.total_amount), 0);
    const paidCount = invoices.filter(
      (i) => i.payment_status === 'paid' || i.payment_status === 'paid_late',
    ).length;
    return { totalAmount, overdueCount, overdueAmount, paidCount };
  }, [invoices]);

  return (
    <>
      <div className="top-bar">
        <div className="top-bar-inner">
          <div>
            <h1>Invoice Ledger</h1>
            <p>Track and manage invoice payments</p>
          </div>
          <div className="controls">
            <select
              value={status}
              onChange={(e) => setStatus(e.target.value as PaymentStatus | '')}
            >
              {STATUS_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
            <span className="count-badge">
              {loading ? '...' : `${invoices.length} invoices`}
            </span>
          </div>
        </div>
      </div>

      <div className="ledger">
        <div className="summary-cards">
          <div className="summary-card">
            <div className="label">Total Invoices</div>
            <div className="value">{loading ? '-' : invoices.length}</div>
            <div className="sub">All matching filters</div>
          </div>
          <div className="summary-card highlight-blue">
            <div className="label">Total Amount</div>
            <div className="value">{loading ? '-' : formatUSD(stats.totalAmount)}</div>
            <div className="sub">Across all invoices</div>
          </div>
          <div className="summary-card highlight-red">
            <div className="label">Overdue</div>
            <div className="value">{loading ? '-' : stats.overdueCount}</div>
            <div className="sub">
              {loading ? '-' : formatUSD(stats.overdueAmount)} outstanding
            </div>
          </div>
          <div className="summary-card highlight-green">
            <div className="label">Collected</div>
            <div className="value">{loading ? '-' : stats.paidCount}</div>
            <div className="sub">Paid or paid late</div>
          </div>
        </div>

        {error && (
          <div className="error-banner">
            <span>&#9888;</span> {error}
          </div>
        )}

        <div className="table-card">
          <div className="table-card-header">
            <h2>Recent Invoices</h2>
          </div>
          {loading ? (
            <div className="loading-container">
              <div className="spinner" />
              <span className="loading-text">Loading invoices...</span>
            </div>
          ) : (
            <InvoiceTable invoices={invoices} />
          )}
        </div>
      </div>
    </>
  );
}

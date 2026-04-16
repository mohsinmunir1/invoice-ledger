import type { Invoice } from '../types/invoice';
import { StatusBadge } from './StatusBadge';

interface InvoiceTableProps {
  invoices: Invoice[];
}

function formatCurrency(amount: string): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(Number(amount));
}

function formatDate(dateStr: string): string {
  return new Date(dateStr + 'T00:00:00').toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
}

const AVATAR_COLORS = [
  '#6366f1', '#8b5cf6', '#ec4899', '#f43f5e',
  '#f97316', '#eab308', '#22c55e', '#14b8a6',
  '#06b6d4', '#3b82f6',
];

function getAvatarColor(name: string): string {
  let hash = 0;
  for (let i = 0; i < name.length; i++) {
    hash = name.charCodeAt(i) + ((hash << 5) - hash);
  }
  return AVATAR_COLORS[Math.abs(hash) % AVATAR_COLORS.length];
}

function getInitials(name: string): string {
  return name
    .split(' ')
    .map((w) => w[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
}

export function InvoiceTable({ invoices }: InvoiceTableProps) {
  if (invoices.length === 0) {
    return (
      <div className="empty-state">
        <div className="empty-icon">&#128203;</div>
        <div className="empty-title">No invoices found</div>
        <div className="empty-sub">Try adjusting your filters</div>
      </div>
    );
  }

  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Invoice</th>
            <th>Customer</th>
            <th>Issued</th>
            <th>Due Date</th>
            <th>Status</th>
            <th className="text-right">Amount</th>
            <th>Aging</th>
            <th className="text-right">Days</th>
          </tr>
        </thead>
        <tbody>
          {invoices.map((inv) => (
            <tr key={inv.invoice_id}>
              <td className="mono">{inv.invoice_number}</td>
              <td>
                <div className="customer-cell">
                  <div
                    className="customer-avatar"
                    style={{ backgroundColor: getAvatarColor(inv.customer_name) }}
                  >
                    {getInitials(inv.customer_name)}
                  </div>
                  <div className="customer-info">
                    <div className="name">{inv.customer_name}</div>
                    <div className="email">{inv.customer_email}</div>
                  </div>
                </div>
              </td>
              <td className="date-cell">{formatDate(inv.issued_date)}</td>
              <td className="date-cell">{formatDate(inv.due_date)}</td>
              <td>
                <StatusBadge status={inv.payment_status} />
              </td>
              <td className="text-right mono amount-cell">
                {formatCurrency(inv.total_amount)}
              </td>
              <td className="aging-cell">{inv.aging_bucket}</td>
              <td className="text-right days-cell">{inv.days_since_issued}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

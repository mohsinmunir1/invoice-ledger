import type { PaymentStatus } from '../types/invoice';

const STATUS_STYLES: Record<PaymentStatus, { bg: string; text: string; dot: string; label: string }> = {
  paid:      { bg: '#ecfdf5', text: '#065f46', dot: '#10b981', label: 'Paid' },
  paid_late: { bg: '#fffbeb', text: '#92400e', dot: '#f59e0b', label: 'Paid Late' },
  pending:   { bg: '#eff6ff', text: '#1e40af', dot: '#3b82f6', label: 'Pending' },
  overdue:   { bg: '#fef2f2', text: '#991b1b', dot: '#ef4444', label: 'Overdue' },
};

interface StatusBadgeProps {
  status: PaymentStatus;
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const s = STATUS_STYLES[status];

  return (
    <span
      className="status-badge"
      style={{ backgroundColor: s.bg, color: s.text }}
    >
      <span className="dot" style={{ backgroundColor: s.dot }} />
      {s.label}
    </span>
  );
}

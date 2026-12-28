/**
 * INR formatting: lakhs/crores or plain thousands.
 * Usage: formatPrice(14500000) -> "₹1.45 Cr"
 *        formatPrice(42000) -> "₹42,000"
 *        formatPrice(42000, true) -> "₹42,000/mo" (for EMI)
 */
export function formatPrice(amount, suffix = '') {
  if (amount == null) return '₹0';
  let num = Number(amount);
  if (num >= 1e7) {
    // crores
    const crores = (num / 1e7).toFixed(2).replace(/\.?0+$/, '');
    return `₹${crores} Cr${suffix}`;
  }
  if (num >= 1e5) {
    // lakhs
    const lakhs = (num / 1e5).toFixed(1).replace(/\.?0+$/, '');
    return `₹${lakhs} L${suffix}`;
  }
  // plain numbers with commas
  const formatted = num.toLocaleString('en-IN');
  return `₹${formatted}${suffix}`;
}

/** EMI calculator given principal, rate% per annum, tenure in months */
export function calculateEMI(principal, annualRate, months) {
  const r = (annualRate / 100) / 12;
  if (r === 0) return principal / months;
  const emi = principal * (r * Math.pow(1 + r, months)) / (Math.pow(1 + r, months) - 1);
  return emi;
}

/** Generate a small inline SVG data-URI to use as fallback for broken images */
export const brokenImageFallback = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%2224%22%20height%3D%2224%22%20viewBox%3D%220%200%2024%2024%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Cpath%20d%3D%22M3%203h%20M3%203l%2018%20M3%2021h%22%20stroke%3D%22%239CA3%22%20stroke-width%3D%222%22%20stroke-linecap%3D%22round%22/%3E%3C/svg%3E';

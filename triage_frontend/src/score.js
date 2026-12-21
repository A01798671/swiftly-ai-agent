/**
 * Convert a backend priority score to the UI 0–10 scale.
 * The API canonical range is 0–1. Values already above 1 are treated as 0–10.
 */
export function priorityOnTenPointScale(score) {
  if (score == null || score === '') return null;
  const value = Number(score);
  if (Number.isNaN(value)) return null;
  const unit = value > 1 ? value / 10 : value;
  const clamped = Math.max(0, Math.min(1, unit));
  return Math.round(clamped * 100) / 10;
}

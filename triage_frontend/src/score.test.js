import { priorityOnTenPointScale } from './score';

test('converts a 0-1 backend priority score onto the 0-10 UI scale', () => {
  expect(priorityOnTenPointScale(0.84)).toBe(8.4);
  expect(priorityOnTenPointScale(0)).toBe(0);
  expect(priorityOnTenPointScale(1)).toBe(10);
});

test('keeps an already normalised 0-10 score on the same scale', () => {
  expect(priorityOnTenPointScale(8.4)).toBe(8.4);
});

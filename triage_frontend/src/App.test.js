import { render, screen } from '@testing-library/react';
import App from './App';

test('renders the submit ticket page', () => {
  render(<App />);
  expect(screen.getByText(/Submit a support ticket/i)).toBeInTheDocument();
});

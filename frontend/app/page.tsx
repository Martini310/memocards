import { redirect } from 'next/navigation';

export default function HomePage() {
  // Redirect to default locale dashboard
  redirect('/en/dashboard');
}


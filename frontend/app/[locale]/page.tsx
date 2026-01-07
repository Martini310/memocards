import { redirect } from 'next/navigation';

export default async function HomePage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  // Redirect to dashboard for now - can be changed to landing page later
  redirect(`/${locale}/dashboard`);
}


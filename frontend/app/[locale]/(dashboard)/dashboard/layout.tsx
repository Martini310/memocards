import { Navbar } from '@/components/layout/navbar';
import { Protected } from '@/components/auth/protected';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <>
      <Navbar />
      <Protected>
        <main className="min-h-screen">{children}</main>
      </Protected>
    </>
  );
}


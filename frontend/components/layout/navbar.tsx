'use client';

import { useTranslations } from 'next-intl';
import { useAuth } from '@/components/providers/auth-provider';
import { Button } from '@/components/ui/button';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { BookOpen, LogOut, Settings } from 'lucide-react';
import { ModeToggle } from '@/components/mode-toggle';

export function Navbar() {
  const t = useTranslations();
  const { user, logout, isAuthenticated } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  // Show a compact nav for unauthenticated users
  if (!isAuthenticated) {
    return (
      <nav className="border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto px-4">
          <div className="flex h-16 items-center justify-between">
            <Link href="/" className="flex items-center gap-2">
              <BookOpen className="h-6 w-6" />
              <span className="font-bold text-lg">{t('app.name')}</span>
            </Link>
            <div>
              <Button variant="ghost" onClick={() => router.push('/login')}>{t('nav.login')}</Button>
            </div>
          </div>
        </div>
      </nav>
    );
  }

  return (
    <nav className="sticky top-0 z-50 border-b bg-background/80 backdrop-blur-md supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto px-4">
        <div className="flex h-16 items-center justify-between">
          <div className="flex items-center gap-6">
            <Link href="/dashboard" className="flex items-center gap-2">
              <BookOpen className="h-6 w-6" />
              <span className="font-bold text-lg">{t('app.name')}</span>
            </Link>
            <div className="hidden md:flex items-center gap-4">
              <Link
                href="/dashboard"
                className={`text-sm font-medium transition-colors hover:text-primary ${pathname?.includes('/dashboard')
                  ? 'text-primary'
                  : 'text-muted-foreground'
                  }`}
              >
                {t('nav.dashboard')}
              </Link>
              <Link
                href="/browse"
                className={`text-sm font-medium transition-colors hover:text-primary ${pathname?.includes('/browse')
                  ? 'text-primary'
                  : 'text-muted-foreground'
                  }`}
              >
                {t('nav.browse')}
              </Link>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <ModeToggle />
            <Link href="/settings">
              <Button variant="ghost" size="icon">
                <Settings className="h-5 w-5" />
              </Button>
            </Link>
            <div className="hidden sm:block text-sm text-muted-foreground">
              {user?.name}
            </div>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut className="h-4 w-4 mr-2" />
              <span className="hidden sm:inline">{t('nav.logout')}</span>
            </Button>
          </div>
        </div>
      </div>
    </nav>
  );
}


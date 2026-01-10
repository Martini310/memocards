'use client';

import { useRouter, usePathname } from 'next/navigation';
import { setCookie } from '@/lib/cookies';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Globe } from 'lucide-react';

export function LanguageSwitcher() {
  const router = useRouter();
  const pathname = usePathname();
  const currentLocale = pathname?.split('/')[1] || 'en';

  const handleLanguageChange = (locale: string) => {
    // Store locale preference in cookie
    setCookie('NEXT_LOCALE', locale, 365); // Store for 1 year

    // Extract current path without locale
    const pathWithoutLocale = pathname?.replace(/^\/[^/]+/, '') || '/';
    router.push(`/${locale}${pathWithoutLocale}`);
  };

  return (
    <div className="flex items-center gap-2">
      <Globe className="h-4 w-4 text-muted-foreground" />
      <Select value={currentLocale} onValueChange={handleLanguageChange}>
        <SelectTrigger className="w-[140px]">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="en">English</SelectItem>
          <SelectItem value="pl">Polski</SelectItem>
        </SelectContent>
      </Select>
    </div>
  );
}

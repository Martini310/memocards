'use client';

import { useState, useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { useTheme } from 'next-themes';
import { useAuth } from '@/components/providers/auth-provider';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Crown } from 'lucide-react';
import { setCookie } from '@/lib/cookies';

export default function SettingsPage() {
  const t = useTranslations();
  const router = useRouter();
  const pathname = usePathname();
  const { theme, setTheme } = useTheme();
  const { user, updateUser } = useAuth();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleLanguageChange = (locale: string) => {
    // Store locale preference in cookie
    setCookie('NEXT_LOCALE', locale, 365); // Store for 1 year

    // Extract current path without locale
    const pathWithoutLocale = pathname?.replace(/^\/[^/]+/, '') || '/dashboard';
    router.push(`/${locale}${pathWithoutLocale}`);
  };

  const currentLocale = pathname?.split('/')[1] || 'en';

  return (
    <div className="container mx-auto px-4 py-8 max-w-2xl">
      <h1 className="text-3xl font-bold mb-8">{t('settings.title')}</h1>

      <div className="space-y-6">
        {/* Account Section */}
        <Card>
          <CardHeader>
            <CardTitle>{t('settings.account')}</CardTitle>
            <CardDescription>{t('settings.accountDescription')}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label>Email</Label>
              <div className="text-sm text-muted-foreground">{user?.email}</div>
            </div>
            <div className="space-y-2">
              <Label>Name</Label>
              <div className="text-sm text-muted-foreground">{user?.name}</div>
            </div>
            {user?.is_premium && (
              <div className="flex items-center gap-2">
                <Badge variant="default" className="bg-yellow-500">
                  <Crown className="h-3 w-3 mr-1" />
                  Premium
                </Badge>
              </div>
            )}
            {!user?.is_premium && (
              <div className="pt-4 border-t">
                <p className="text-sm text-muted-foreground mb-4">
                  {t('settings.plan')}: Free
                </p>
                <Button variant="outline" disabled>
                  {t('settings.upgrade')} (Coming Soon)
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Preferences Section */}
        <Card>
          <CardHeader>
            <CardTitle>{t('settings.preferences')}</CardTitle>
            <CardDescription>{t('settings.customizeExperience')}</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Language */}
            <div className="space-y-2">
              <Label>{t('settings.language')}</Label>
              <Select value={currentLocale} onValueChange={handleLanguageChange}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="en">English</SelectItem>
                  <SelectItem value="pl">Polski</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Theme */}
            {mounted && (
              <div className="space-y-2">
                <Label>{t('settings.theme')}</Label>
                <Select value={theme} onValueChange={setTheme}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="light">{t('settings.themes.light')}</SelectItem>
                    <SelectItem value="dark">{t('settings.themes.dark')}</SelectItem>
                    <SelectItem value="system">{t('settings.themes.system')}</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}


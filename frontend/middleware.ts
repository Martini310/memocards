import createMiddleware from 'next-intl/middleware';
import { locales, defaultLocale } from './i18n/config';
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

const intlMiddleware = createMiddleware({
  locales: locales as unknown as string[],
  defaultLocale,
  localePrefix: 'always',
});

export default function middleware(req: NextRequest) {
  const pathname = req.nextUrl.pathname;

  // Check if there's a locale cookie preference
  const localeCookie = req.cookies.get('NEXT_LOCALE')?.value;
  const preferredLocale = localeCookie && locales.includes(localeCookie as any) ? localeCookie : defaultLocale;

  // Extract current locale from pathname
  const pathnameLocale = pathname.split('/')[1];
  const hasLocaleInPath = locales.includes(pathnameLocale as any);

  // If user has a locale preference cookie and it differs from URL, redirect
  if (hasLocaleInPath && localeCookie && pathnameLocale !== preferredLocale) {
    const pathWithoutLocale = pathname.replace(`/${pathnameLocale}`, '');
    const redirectUrl = new URL(`/${preferredLocale}${pathWithoutLocale}`, req.url);
    // Copy search params
    req.nextUrl.searchParams.forEach((value, key) => {
      redirectUrl.searchParams.set(key, value);
    });
    return NextResponse.redirect(redirectUrl);
  }

  // Run i18n middleware
  const result = intlMiddleware(req as any);

  // Redirect bare auth routes to locale-aware variants
  if (pathname === '/login' || pathname === '/register') {
    const locale = localeCookie || defaultLocale;
    const redirectUrl = new URL(`/${locale}${pathname}`, req.url);
    return NextResponse.redirect(redirectUrl);
  }

  // Redirect bare deck routes (e.g. /deck/<id>) to localized variants
  if (pathname === '/deck' || pathname.startsWith('/deck/')) {
    const locale = localeCookie || defaultLocale;
    const redirectUrl = new URL(`/${locale}${pathname}`, req.url);
    return NextResponse.redirect(redirectUrl);
  }

  // Redirect bare browse routes to localized variants
  if (pathname === '/browse' || pathname.startsWith('/browse/')) {
    const locale = localeCookie || defaultLocale;
    const redirectUrl = new URL(`/${locale}${pathname}`, req.url);
    return NextResponse.redirect(redirectUrl);
  }

  const protectedPaths = ['/dashboard', '/settings', '/learn'];
  const isProtected = protectedPaths.some((p) => pathname === p || pathname.startsWith(`${p}/`));

  if (isProtected) {
    const hasAccess = req.cookies.get('mc_access') || req.cookies.get('mc_refresh');
    if (!hasAccess) {
      const locale = localeCookie || defaultLocale;
      const loginUrl = new URL(`/${locale}/login`, req.url);
      loginUrl.searchParams.set('next', pathname);
      return NextResponse.redirect(loginUrl);
    }
  }

  return result;
}

export const config = {
  matcher: ['/', '/login', '/register', '/deck/:path*', '/browse/:path*', '/(en|pl)/:path*', '/dashboard/:path*', '/settings/:path*', '/learn/:path*'],
};

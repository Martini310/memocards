import createMiddleware from 'next-intl/middleware';
import { locales, defaultLocale } from './i18n/config';
import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

const intlMiddleware = createMiddleware({
  locales: locales as unknown as string[],
  defaultLocale,
});

export default function middleware(req: NextRequest) {
  // Run i18n middleware first
  const result = intlMiddleware(req as any);

  // Protect important paths server-side via cookie presence
  const pathname = req.nextUrl.pathname;

  // Redirect bare auth routes to locale-aware variants
  if (pathname === '/login' || pathname === '/register') {
    const locale = (req.nextUrl && req.nextUrl.locale) || defaultLocale;
    const redirectUrl = new URL(`/${locale}${pathname}`, req.url);
    return NextResponse.redirect(redirectUrl);
  }

  // Redirect bare deck routes (e.g. /deck/<id>) to localized variants
  if (pathname === '/deck' || pathname.startsWith('/deck/')) {
    const locale = (req.nextUrl && req.nextUrl.locale) || defaultLocale;
    const redirectUrl = new URL(`/${locale}${pathname}`, req.url);
    return NextResponse.redirect(redirectUrl);
  }

  // Redirect bare browse routes to localized variants
  if (pathname === '/browse' || pathname.startsWith('/browse/')) {
    const locale = (req.nextUrl && req.nextUrl.locale) || defaultLocale;
    const redirectUrl = new URL(`/${locale}${pathname}`, req.url);
    return NextResponse.redirect(redirectUrl);
  }

  const protectedPaths = ['/dashboard', '/settings', '/learn'];
  const isProtected = protectedPaths.some((p) => pathname === p || pathname.startsWith(`${p}/`));

  if (isProtected) {
    const hasAccess = req.cookies.get('mc_access') || req.cookies.get('mc_refresh');
    if (!hasAccess) {
      const locale = (req.nextUrl && req.nextUrl.locale) || defaultLocale;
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

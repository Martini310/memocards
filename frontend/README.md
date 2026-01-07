# Memocards Frontend

Modern, mobile-first frontend for Memocards built with Next.js, TypeScript, and Tailwind CSS.

## Tech Stack

- **Next.js 15** (App Router)
- **TypeScript** - Full type safety
- **Tailwind CSS** - Utility-first styling
- **next-intl** - Internationalization (PL/EN)
- **next-themes** - Dark mode support
- **Radix UI** - Accessible component primitives
- **Sonner** - Toast notifications

## Getting Started

### Prerequisites

- Node.js 18+ 
- Yarn (or npm)

### Installation

1. Install dependencies:

```bash
yarn install
```

2. Create `.env.local` file:

```bash
cp .env.local.example .env.local
```

3. Configure environment variables:

```env
NEXT_PUBLIC_BACKEND_URL=https://your-backend-url.com
```

### Development

Run the development server:

```bash
yarn dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Building for Production

```bash
yarn build
yarn start
```

## Project Structure

```
frontend/
  app/                          # Next.js App Router
    [locale]/                   # Internationalized routes
      (auth)/                   # Authentication routes
        login/
        register/
      (dashboard)/              # Protected routes
        dashboard/
        learn/[deckId]/
        settings/
    layout.tsx                  # Root layout
    page.tsx                    # Home page
  components/
    ui/                         # Reusable UI components (shadcn/ui)
    decks/                      # Deck-related components
    learning/                   # Learning flow components
    layout/                     # Layout components (Navbar, etc.)
    providers/                  # Context providers
  hooks/                        # Custom React hooks
  lib/                          # Utilities and API client
    api.ts                      # Typed API client
    utils.ts                    # Helper functions
  messages/                     # i18n translation files
    en.json
    pl.json
  public/                       # Static assets
    icons/                      # PWA icons
    manifest.json               # PWA manifest
```

## Features

### ✅ Implemented

- **Authentication**: Login, Register, JWT handling
- **Dashboard**: Overview with stats, deck list
- **Deck Management**: Create, edit, delete decks
- **Learning Flow**: Flashcard view, grading (0-5), session summary
- **Settings**: Language switcher, theme toggle
- **Internationalization**: Polish and English support
- **Dark Mode**: System preference with manual override
- **PWA Ready**: Manifest and icons configured
- **Mobile-First**: Responsive design with touch-friendly UI
- **TypeScript**: Full type safety across the codebase

### 🚧 Future Enhancements

- Offline support with service worker
- Deck view page (browse cards in a deck)
- Card creation/editing UI
- Browse public decks
- Premium features UI
- Image upload for cards
- Audio playback from backend TTS

## API Integration

The frontend uses a typed API client located in `lib/api.ts`. All API calls are:

- **Typed**: Full TypeScript support
- **Authenticated**: JWT tokens automatically injected
- **Error Handling**: Centralized error handling with 401 redirect
- **Versioned**: Ready for `/api/v1` endpoints

## Internationalization

The app supports multiple languages using `next-intl`:

- **English** (`/en/*`)
- **Polish** (`/pl/*`)

Language can be changed in Settings. The middleware automatically handles locale routing.

## PWA Support

The app is configured as a Progressive Web App:

- `manifest.json` configured
- Icons ready (need to be generated)
- Installable on mobile devices
- Offline support can be added later

To generate PWA icons, use a tool like [PWA Asset Generator](https://github.com/onderceylan/pwa-asset-generator).

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `NEXT_PUBLIC_BACKEND_URL` | Backend API base URL | Yes |

## Code Quality

- **TypeScript**: Strict mode enabled
- **ESLint**: Next.js recommended config
- **Component Structure**: Reusable, composable components
- **Error Handling**: Graceful degradation
- **Accessibility**: ARIA labels and keyboard navigation

## Development Notes

### Adding New Pages

1. Create page in `app/[locale]/` directory
2. Add route group if needed (e.g., `(dashboard)`)
3. Use `useTranslations()` for i18n
4. Wrap with layout if needed

### Adding New Components

1. Place in appropriate `components/` subdirectory
2. Use TypeScript with proper types
3. Follow existing component patterns
4. Use shadcn/ui components when possible

### API Client

All API calls go through `lib/api.ts`. To add new endpoints:

1. Add type definitions
2. Add method to `ApiClient` class
3. Use typed responses

## Troubleshooting

### Build Errors

- Ensure all TypeScript types are correct
- Check that all imports use correct paths (`@/` alias)
- Verify environment variables are set

### API Errors

- Check `NEXT_PUBLIC_BACKEND_URL` is correct
- Verify backend is running and accessible
- Check browser console for CORS issues

### i18n Issues

- Ensure locale is in `i18n/config.ts`
- Check translation keys exist in `messages/*.json`
- Verify middleware is configured correctly

## License

See main project README.

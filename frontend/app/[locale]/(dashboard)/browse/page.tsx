'use client';

import { useEffect, useState } from 'react';
import { useTranslations } from 'next-intl';
import { api, type Deck } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { toast } from 'sonner';
import { Plus } from 'lucide-react';
import { DeckCard } from '@/components/decks/deck-card';

export default function BrowsePage() {
  const t = useTranslations();
  const [officialDecks, setOfficialDecks] = useState<Deck[]>([]);
  const [publicDecks, setPublicDecks] = useState<Deck[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadDecks = async () => {
      try {
        setLoading(true);
        const [officialResp, publicResp] = await Promise.all([
          api.getOfficialDecks(),
          api.getPublicDecks(),
        ]);

        const officialList: Deck[] = Array.isArray(officialResp)
          ? officialResp
          : [];

        const publicList: Deck[] = Array.isArray(publicResp)
          ? publicResp
          : [];

        setOfficialDecks(officialList);
        setPublicDecks(publicList);
      } catch (error) {
        toast.error(t('common.error'));
      } finally {
        setLoading(false);
      }
    };

    loadDecks();
  }, [t]);

  const handleCopyDeck = async (deckId: number | string) => {
    try {
      await api.copyDeck(deckId);
      toast.success(t('browse.addToCollection'));
      // Refresh decks
      window.location.reload();
    } catch (error) {
      toast.error(t('common.error'));
    }
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton className="h-12 w-64 mb-8" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-48" />
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">{t('browse.title')}</h1>

      {/* Official Decks */}
      <div className="mb-12">
        <h2 className="text-2xl font-semibold mb-4">{t('browse.official')}</h2>
        {(officialDecks?.length ?? 0) === 0 ? (
          <Card className="p-8 text-center">
            <p className="text-muted-foreground">{t('browse.noDecks')}</p>
          </Card>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {(officialDecks ?? []).map((deck) => (
              <Card key={deck.id} className="hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle>{deck.title}</CardTitle>
                  {deck.description && (
                    <CardDescription>{deck.description}</CardDescription>
                  )}
                </CardHeader>
                <CardContent>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">
                      {deck.card_count} {t('deck.cards')}
                    </span>
                    <Button
                      size="sm"
                      onClick={() => handleCopyDeck(deck.id)}
                    >
                      <Plus className="h-4 w-4 mr-2" />
                      {t('browse.addToCollection')}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>

      {/* Community Decks */}
      <div>
        <h2 className="text-2xl font-semibold mb-4">{t('browse.community')}</h2>
        {(publicDecks?.length ?? 0) === 0 ? (
          <Card className="p-8 text-center">
            <p className="text-muted-foreground">{t('browse.noDecks')}</p>
          </Card>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {(publicDecks ?? []).map((deck) => (
              <Card key={deck.id} className="hover:shadow-md transition-shadow">
                <CardHeader>
                  <CardTitle>{deck.title}</CardTitle>
                  {deck.description && (
                    <CardDescription>{deck.description}</CardDescription>
                  )}
                </CardHeader>
                <CardContent>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">
                      {deck.card_count} {t('deck.cards')}
                    </span>
                    <Button
                      size="sm"
                      onClick={() => handleCopyDeck(deck.id)}
                    >
                      <Plus className="h-4 w-4 mr-2" />
                      {t('browse.addToCollection')}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}


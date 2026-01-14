'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { api, type Deck, type Flashcard } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { toast } from 'sonner';
import { ArrowLeft, Plus, Play, Download } from 'lucide-react';
import Link from 'next/link';
import { CreateCardDialog } from '@/components/decks/create-card-dialog';

export default function DeckViewPage() {
  const t = useTranslations();
  const params = useParams();
  const router = useRouter();
  const deckId = params?.deckId;

  const [deck, setDeck] = useState<Deck | null>(null);
  const [cards, setCards] = useState<Flashcard[]>([]);
  const [loading, setLoading] = useState(true);

  const [dialogOpen, setDialogOpen] = useState(false);
  const [creating, setCreating] = useState(false);

  const handleCreateCard = async (data: { front: string; back: string }) => {
    if (!deckId) return;
    try {
      setCreating(true);
      await api.createCard(deckId as any, data);
      const updated = await api.getDeckCards(deckId as any);
      setCards(updated.cards);
      setDialogOpen(false);
      toast.success(t('card.created'));
    } catch (error) {
      toast.error(t('common.error'));
    } finally {
      setCreating(false);
    }
  };

  const handleExport = async () => {
    if (!deckId) return;
    try {
      const blob = await api.exportDeck(deckId as any);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${deck?.title || 'deck'}.csv`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      toast.success(t('deck.export.success'));
    } catch (error) {
      toast.error(t('deck.export.error'));
    }
  };

  useEffect(() => {
    const loadDeck = async () => {
      try {
        setLoading(true);
        const [deckData, cardsData] = await Promise.all([
          api.getDeck(deckId as any),
          api.getDeckCards(deckId as any),
        ]);
        setDeck(deckData);
        setCards(cardsData.cards);
      } catch (error) {
        toast.error(t('common.error'));
        router.push('/dashboard');
      } finally {
        setLoading(false);
      }
    };
    if (deckId) {
      loadDeck();
    }
  }, [params?.deckId, router, t]);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton className="h-64 w-full mb-8" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-48" />
          ))}
        </div>
      </div>
    );
  }

  if (!deck) {
    return null;
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="flex items-center gap-4 mb-8">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/dashboard">
            <ArrowLeft className="h-5 w-5" />
          </Link>
        </Button>
        <div className="flex-1">
          <h1 className="text-3xl font-bold">{deck.title}</h1>
          {deck.description && (
            <p className="text-muted-foreground mt-2">{deck.description}</p>
          )}
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={handleExport}>
            <Download className="h-4 w-4 mr-2" />
            {t('deck.export.export')}
          </Button>
          <Button asChild>
            <Link href={`/learn/${deckId}`}>
              <Play className="h-4 w-4 mr-2" />
              {t('deck.study')}
            </Link>
          </Button>
          <Button variant="outline" onClick={() => setDialogOpen(true)}>
            <Plus className="h-4 w-4 mr-2" />
            {t('deck.addCard')}
          </Button>
        </div>
      </div>

      {/* Cards List */}
      {cards.length === 0 ? (
        <Card className="p-12 text-center">
          <p className="text-muted-foreground mb-4">No cards in this deck yet.</p>
          <Button onClick={() => setDialogOpen(true)}>
            <Plus className="h-4 w-4 mr-2" />
            {t('deck.addCard')}
          </Button>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {cards.map((card) => (
            <Card key={card.id} className="hover:shadow-md transition-shadow">
              <CardHeader>
                <CardTitle className="text-lg">{t('card.front')}</CardTitle>
                <CardDescription className="line-clamp-2">{card.front}</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="text-sm font-medium">{t('card.back')}</div>
                  <p className="text-sm text-muted-foreground line-clamp-2">{card.back}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
      <CreateCardDialog open={dialogOpen} onOpenChange={setDialogOpen} onSubmit={handleCreateCard} loading={creating} />
    </div>
  );
}


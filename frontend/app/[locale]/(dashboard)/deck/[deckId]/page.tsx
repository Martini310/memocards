'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { api, type Deck, type Flashcard } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { toast } from 'sonner';
import { ArrowLeft, Plus, Play, Download, Edit, Trash2 } from 'lucide-react';
import Link from 'next/link';
import { CreateCardDialog } from '@/components/decks/create-card-dialog';
import { CreateDeckDialog } from '@/components/decks/create-deck-dialog';

interface CardFormData {
  front: string;
  back: string;
  imageUrl?: string;
  audioUrl?: string;
  context?: string;
}

export default function DeckViewPage() {
  const t = useTranslations();
  const params = useParams();
  const router = useRouter();
  // Ensure deckId is a string (route params can be string | string[] | undefined)
  const deckId = typeof params?.deckId === 'string' ? params.deckId : undefined;

  const [deck, setDeck] = useState<Deck | null>(null);
  const [cards, setCards] = useState<Flashcard[]>([]);
  const [loading, setLoading] = useState(true);

  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingCard, setEditingCard] = useState<Flashcard | null>(null);
  const [editingDeck, setEditingDeck] = useState<Deck | null>(null);
  const [deckDialogOpen, setDeckDialogOpen] = useState(false);
  const [creating, setCreating] = useState(false);
  const [updatingDeck, setUpdatingDeck] = useState(false);

  const loadCards = async () => {
    if (!deckId) return;
    try {
      const updated = await api.getDeckCards(deckId);
      setCards(updated.cards);
    } catch (error) {
      toast.error(t('common.error'));
    }
  };

  const handleCreateCard = async (data: CardFormData) => {
    if (!deckId) return;
    try {
      setCreating(true);
      await api.createCard(deckId, data);
      await loadCards();
      setDialogOpen(false);
      toast.success(t('card.created'));
    } catch (error) {
      toast.error(t('common.error'));
    } finally {
      setCreating(false);
    }
  };

  const handleEditCard = async (data: CardFormData) => {
    if (!editingCard) return;
    try {
      setCreating(true);
      await api.updateCard(editingCard.id, data);
      await loadCards();
      setEditingCard(null);
      setDialogOpen(false);
      toast.success(t('card.updated'));
    } catch (error) {
      toast.error(t('common.error'));
    } finally {
      setCreating(false);
    }
  };

  const handleDeleteCard = async (cardId: string | number) => {
    if (!confirm(t('common.confirm'))) return;
    try {
      await api.deleteCard(cardId);
      await loadCards();
      toast.success(t('card.deleted'));
    } catch (error) {
      toast.error(t('common.error'));
    }
  };

  const openEditDialog = (card: Flashcard) => {
    setEditingCard(card);
    setDialogOpen(true);
  };

  const openCreateDialog = () => {
    setEditingCard(null);
    setDialogOpen(true);
  };

  const closeDialog = () => {
    setDialogOpen(false);
    setEditingCard(null);
  };

  const handleEditDeck = async (data: Partial<Deck>) => {
    if (!deckId) return;
    try {
      setUpdatingDeck(true);
      const updatedDeck = await api.updateDeck(deckId, data);
      setDeck(updatedDeck);
      setDeckDialogOpen(false);
      setEditingDeck(null);
      toast.success(t('deck.updated') || 'Deck updated');
    } catch (error) {
      toast.error(t('common.error'));
    } finally {
      setUpdatingDeck(false);
    }
  };

  const openEditDeckDialog = () => {
    if (deck) {
      setEditingDeck(deck);
      setDeckDialogOpen(true);
    }
  };

  const closeDeckDialog = () => {
    setDeckDialogOpen(false);
    setEditingDeck(null);
  };

  const handleExport = async () => {
    if (!deckId) return;
    try {
      const blob = await api.exportDeck(deckId);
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
    if (!deckId) {
      router.push('/dashboard');
      return;
    }

    const loadDeck = async () => {
      try {
        setLoading(true);
        const [deckData, cardsData] = await Promise.all([
          api.getDeck(deckId),
          api.getDeckCards(deckId),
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

    loadDeck();
  }, [deckId, router, t]);

  if (!deckId) {
    return null;
  }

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
          <Button variant="outline" onClick={openEditDeckDialog}>
            <Edit className="h-4 w-4 mr-2" />
            {t('deck.edit')}
          </Button>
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
          <Button variant="outline" onClick={openCreateDialog}>
            <Plus className="h-4 w-4 mr-2" />
            {t('deck.addCard')}
          </Button>
        </div>
      </div>

      {/* Cards List */}
      {cards.length === 0 ? (
        <Card className="p-12 text-center">
          <p className="text-muted-foreground mb-4">No cards in this deck yet.</p>
          <Button onClick={openCreateDialog}>
            <Plus className="h-4 w-4 mr-2" />
            {t('deck.addCard')}
          </Button>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {cards.map((card) => (
            <Card key={card.id} className="hover:shadow-md transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <CardTitle className="text-lg">{t('card.front')}</CardTitle>
                    <CardDescription className="line-clamp-2">{card.front}</CardDescription>
                  </div>
                  <div className="flex gap-1 ml-2">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8"
                      onClick={() => openEditDialog(card)}
                    >
                      <Edit className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 text-destructive hover:text-destructive"
                      onClick={() => handleDeleteCard(card.id)}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="text-sm font-medium">{t('card.back')}</div>
                  <p className="text-sm text-muted-foreground line-clamp-2">{card.back}</p>
                  {card.image_path && (
                    <div className="mt-2">
                      <img
                        src={card.image_path}
                        alt="Card image"
                        className="w-full h-32 object-cover rounded"
                        onError={(e) => {
                          (e.target as HTMLImageElement).style.display = 'none';
                        }}
                      />
                    </div>
                  )}
                  {card.metadata?.context && (
                    <div className="mt-2 text-xs text-muted-foreground">
                      <span className="font-medium">{t('card.context')}:</span> {card.metadata.context}
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
      <CreateCardDialog
        open={dialogOpen}
        onOpenChange={closeDialog}
        onSubmit={editingCard ? handleEditCard : handleCreateCard}
        loading={creating}
        card={editingCard}
      />
      <CreateDeckDialog
        open={deckDialogOpen}
        onOpenChange={closeDeckDialog}
        onSubmit={handleEditDeck}
        loading={updatingDeck}
        deck={editingDeck}
      />
    </div>
  );
}


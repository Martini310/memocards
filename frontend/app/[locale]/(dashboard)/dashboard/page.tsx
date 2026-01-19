'use client';

import { useEffect, useState, useCallback } from 'react';
import { useTranslations } from 'next-intl';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/components/providers/auth-provider';
import { api, type Deck, type LearningStats } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { toast } from 'sonner';
import { Plus, BookOpen, Target, Layers, Upload } from 'lucide-react';
import { CreateDeckDialog } from '@/components/decks/create-deck-dialog';
import { ImportDeckDialog } from '@/components/decks/import-deck-dialog';
import { DeckCard } from '@/components/decks/deck-card';

export default function DashboardPage() {
  const t = useTranslations();
  const router = useRouter();
  const { user } = useAuth();
  const [decks, setDecks] = useState<Deck[]>([]);
  const [stats, setStats] = useState<Record<string, LearningStats>>({});
  const [loading, setLoading] = useState(true);
  const [createDialogOpen, setCreateDialogOpen] = useState(false);
  const [importDialogOpen, setImportDialogOpen] = useState(false);
  const [editingDeck, setEditingDeck] = useState<Deck | null>(null);
  const [creating, setCreating] = useState(false);
  const [totalDue, setTotalDue] = useState(0);

  const loadData = useCallback(async () => {
    try {
      const [decksRes, dueRes] = await Promise.all([
        api.getMyDecks(),
        api.getAllStats(),
      ]);

      setDecks(decksRes.decks);
      setTotalDue(dueRes.total_due || 0);

      // Load stats for each deck
      const deckStats: Record<string, LearningStats> = {};
      for (const deck of decksRes.decks) {
        try {
          const statsRes = await api.getDeckStats(deck.id);
          deckStats[deck.id] = statsRes;
        } catch (e) {
          // Stats may not exist yet
        }
      }
      setStats(deckStats);
    } catch (error) {
      toast.error(t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleCreateDeck = async (data: Partial<Deck>) => {
    setCreating(true);
    try {
      const newDeck = await api.createDeck(data);
      setDecks([newDeck, ...decks]);
      setCreateDialogOpen(false);
      toast.success('Deck created!');
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : 'Failed to create deck'
      );
    } finally {
      setCreating(false);
    }
  };

  const handleEditDeck = async (data: Partial<Deck>) => {
    if (!editingDeck) return;
    setCreating(true);
    try {
      const updatedDeck = await api.updateDeck(editingDeck.id, data);
      setDecks(decks.map((d) => (d.id === editingDeck.id ? updatedDeck : d)));
      setEditingDeck(null);
      setCreateDialogOpen(false);
      toast.success('Deck updated!');
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : 'Failed to update deck'
      );
    } finally {
      setCreating(false);
    }
  };

  const openEditDialog = (deck: Deck) => {
    setEditingDeck(deck);
    setCreateDialogOpen(true);
  };

  const openCreateDialog = () => {
    setEditingDeck(null);
    setCreateDialogOpen(true);
  };

  const closeDialog = () => {
    setCreateDialogOpen(false);
    setEditingDeck(null);
  };

  const handleDeleteDeck = async (deckId: number | string) => {
    if (!window.confirm(t('common.confirm'))) return;

    try {
      await api.deleteDeck(deckId);
      setDecks(decks.filter((d) => d.id !== deckId));
      toast.success('Deck deleted');
    } catch (error) {
      toast.error('Failed to delete deck');
    }
  };

  const handleImportSuccess = async (deck: Deck) => {
    await loadData();
  };

  const totalCards = decks.reduce((sum, d) => sum + d.card_count, 0);

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <div className="grid gap-4 md:grid-cols-3 mb-8">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-24" />
          ))}
        </div>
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
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold">
            {t('dashboard.welcome')}, {user?.name?.split(' ')[0]}!
          </h1>
          <p className="text-muted-foreground">{t('dashboard.title')}</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => setImportDialogOpen(true)}>
            <Upload className="h-4 w-4 mr-2" />
            {t('deck.import.import')}
          </Button>
          <Button onClick={openCreateDialog}>
            <Plus className="h-4 w-4 mr-2" />
            {t('dashboard.createDeck')}
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-3 mb-8">
        <Card className="bg-gradient-to-br from-indigo-500 to-indigo-600 text-white border-0 shadow-lg shadow-indigo-500/20">
          <CardContent className="flex items-center gap-4 p-6">
            <div className="h-12 w-12 rounded-2xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
              <Target className="h-6 w-6 text-white" />
            </div>
            <div>
              <p className="text-3xl font-bold">{totalDue}</p>
              <p className="text-sm text-indigo-100 font-medium">
                {t('dashboard.dueToday')}
              </p>
            </div>
          </CardContent>
        </Card>
        <Card className="bg-gradient-to-br from-emerald-500 to-emerald-600 text-white border-0 shadow-lg shadow-emerald-500/20">
          <CardContent className="flex items-center gap-4 p-6">
            <div className="h-12 w-12 rounded-2xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
              <BookOpen className="h-6 w-6 text-white" />
            </div>
            <div>
              <p className="text-3xl font-bold">{totalCards}</p>
              <p className="text-sm text-emerald-100 font-medium">
                {t('dashboard.totalCards')}
              </p>
            </div>
          </CardContent>
        </Card>
        <Card className="bg-gradient-to-br from-blue-500 to-blue-600 text-white border-0 shadow-lg shadow-blue-500/20">
          <CardContent className="flex items-center gap-4 p-6">
            <div className="h-12 w-12 rounded-2xl bg-white/20 backdrop-blur-sm flex items-center justify-center">
              <Layers className="h-6 w-6 text-white" />
            </div>
            <div>
              <p className="text-3xl font-bold">{decks.length}</p>
              <p className="text-sm text-blue-100 font-medium">
                {t('dashboard.decksCount')}
              </p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Decks Grid */}
      {decks.length === 0 ? (
        <Card className="p-12 text-center">
          <BookOpen className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
          <h3 className="text-lg font-medium mb-2">{t('dashboard.noDecks')}</h3>
          <p className="text-muted-foreground mb-4">
            Create your first deck to start learning
          </p>
          <Button onClick={() => setCreateDialogOpen(true)}>
            <Plus className="h-4 w-4 mr-2" />
            {t('dashboard.createDeck')}
          </Button>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {decks.map((deck) => (
            <DeckCard
              key={deck.id}
              deck={deck}
              stats={stats[deck.id]}
              onDelete={handleDeleteDeck}
              onStudy={(id) => router.push(`/learn/${id}`)}
              onEdit={openEditDialog}
            />
          ))}
        </div>
      )}

      <CreateDeckDialog
        open={createDialogOpen}
        onOpenChange={closeDialog}
        onSubmit={editingDeck ? handleEditDeck : handleCreateDeck}
        loading={creating}
        deck={editingDeck}
      />
      <ImportDeckDialog
        open={importDialogOpen}
        onOpenChange={setImportDialogOpen}
        onSuccess={handleImportSuccess}
      />
    </div>
  );
}


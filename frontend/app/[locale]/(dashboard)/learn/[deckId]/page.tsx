'use client';

import { useEffect, useState, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { api, type Flashcard, type LearningSession, type Deck } from '@/lib/api';
import { LearningCard } from '@/components/learning/learning-card';
import { SessionComplete } from '@/components/learning/session-complete';
import { Skeleton } from '@/components/ui/skeleton';
import { toast } from 'sonner';

interface SessionStats {
  cards_reviewed: number;
  cards_correct: number;
  duration_seconds: number;
  next_cards_due?: number;
}

export default function LearnPage() {
  const t = useTranslations();
  const params = useParams();
  const router = useRouter();
  // Ensure deckId is a string (route params can be string | string[] | undefined)
  const deckId = typeof params?.deckId === 'string' ? params.deckId : undefined;

  const [session, setSession] = useState<LearningSession | null>(null);
  const [allCards, setAllCards] = useState<Flashcard[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [sessionComplete, setSessionComplete] = useState(false);
  const [sessionStats, setSessionStats] = useState<SessionStats>({
    cards_reviewed: 0,
    cards_correct: 0,
    duration_seconds: 0,
  });
  const [startTime] = useState(Date.now());
  const [deckTitle, setDeckTitle] = useState('');
  const [deck, setDeck] = useState<Deck | null>(null);

  useEffect(() => {
    if (!deckId) {
      router.push('/dashboard');
      return;
    }

    const loadSession = async () => {
      try {
        setLoading(true);
        const [sessionData, deckData] = await Promise.all([
          api.getSession(deckId, 10),
          api.getDeck(deckId),
        ]);

        setDeckTitle(deckData.title);
        setDeck(deckData);
        setSession(sessionData);
        const cards = [...sessionData.new_cards, ...sessionData.review_cards];
        setAllCards(cards);
      } catch (error) {
        toast.error(t('common.error'));
        router.push('/dashboard');
      } finally {
        setLoading(false);
      }
    };

    loadSession();
  }, [deckId, router, t]);

  const handleReview = useCallback(
    async (cardId: string | number, grade: number, responseTimeMs: number) => {
      try {
        await api.reviewCard({
          card_id: cardId,
          grade,
          response_time_ms: responseTimeMs,
        });

        const isCorrect = grade >= 4;
        setSessionStats((prev) => ({
          ...prev,
          cards_reviewed: prev.cards_reviewed + 1,
          cards_correct: prev.cards_correct + (isCorrect ? 1 : 0),
          duration_seconds: Math.floor((Date.now() - startTime) / 1000),
        }));

        // Move to next card
        if (currentIndex < allCards.length - 1) {
          setCurrentIndex(currentIndex + 1);
        } else {
          // Session complete
          setSessionComplete(true);
        }
      } catch (error) {
        toast.error('Failed to save review');
      }
    },
    [currentIndex, allCards.length, startTime]
  );

  const handleContinue = async () => {
    if (!deckId) return;
    
    // Reload session for more cards
    try {
      const sessionData = await api.getSession(deckId, 10);
      const cards = [...sessionData.new_cards, ...sessionData.review_cards];
      if (cards.length > 0) {
        setAllCards(cards);
        setCurrentIndex(0);
        setSessionComplete(false);
        setSessionStats({
          cards_reviewed: 0,
          cards_correct: 0,
          duration_seconds: 0,
        });
      } else {
        router.push('/dashboard');
      }
    } catch (error) {
      toast.error(t('common.error'));
    }
  };

  const handleBackToDeck = () => {
    if (!deckId) return;
    router.push(`/deck/${deckId}`);
  };

  if (!deckId) {
    return null;
  }

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8">
        <Skeleton className="h-96 w-full max-w-2xl mx-auto" />
      </div>
    );
  }

  if (sessionComplete || allCards.length === 0) {
    return (
      <div className="container mx-auto px-4 py-8">
        <SessionComplete
          stats={sessionStats}
          deckId={deckId}
          deckTitle={deckTitle}
          onContinue={handleContinue}
          onBackToDeck={handleBackToDeck}
        />
      </div>
    );
  }

  const currentCard = allCards[currentIndex];

  if (!currentCard) {
    return null;
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <LearningCard
        card={currentCard}
        onReview={handleReview}
        cardIndex={currentIndex}
        totalCards={allCards.length}
        sourceLanguage={deck?.source_language}
        targetLanguage={deck?.target_language}
      />
    </div>
  );
}


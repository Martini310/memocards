'use client';

import { useTranslations } from 'next-intl';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Trophy, ArrowRight } from 'lucide-react';

interface SessionStats {
  cards_reviewed: number;
  cards_correct: number;
  duration_seconds: number;
  next_cards_due?: number;
}

interface SessionCompleteProps {
  stats: SessionStats;
  deckId: string | number;
  deckTitle: string;
  onContinue: () => void;
  onBackToDeck: () => void;
}

export function SessionComplete({
  stats,
  deckId,
  deckTitle,
  onContinue,
  onBackToDeck,
}: SessionCompleteProps) {
  const t = useTranslations();

  const accuracy =
    stats.cards_reviewed > 0
      ? Math.round((stats.cards_correct / stats.cards_reviewed) * 100)
      : 0;

  const formatDuration = (seconds: number) => {
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}m ${secs}s`;
  };

  return (
    <div className="w-full max-w-md mx-auto">
      <Card>
        <CardHeader className="text-center pb-2">
          <div className="mx-auto mb-4 h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center">
            <Trophy className="h-8 w-8 text-primary" />
          </div>
          <CardTitle className="text-2xl">{t('learning.complete')}</CardTitle>
          <p className="text-muted-foreground">{deckTitle}</p>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Stats Grid */}
          <div className="grid grid-cols-3 gap-4 text-center">
            <div className="space-y-1">
              <div className="text-2xl font-bold text-primary">
                {stats.cards_reviewed}
              </div>
              <div className="text-xs text-muted-foreground">
                {t('learning.cardsReviewed')}
              </div>
            </div>
            <div className="space-y-1">
              <div className="text-2xl font-bold text-emerald-500">
                {accuracy}%
              </div>
              <div className="text-xs text-muted-foreground">
                {t('learning.accuracy')}
              </div>
            </div>
            <div className="space-y-1">
              <div className="text-2xl font-bold">
                {formatDuration(stats.duration_seconds)}
              </div>
              <div className="text-xs text-muted-foreground">Duration</div>
            </div>
          </div>

          {/* Accuracy Progress */}
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span>{t('learning.accuracy')}</span>
              <span className="font-medium">{accuracy}%</span>
            </div>
            <Progress
              value={accuracy}
              className={`h-3 ${
                accuracy >= 80
                  ? '[&>div]:bg-emerald-500'
                  : accuracy >= 50
                    ? '[&>div]:bg-yellow-500'
                    : '[&>div]:bg-red-500'
              }`}
            />
          </div>

          {/* Next cards info */}
          {stats.next_cards_due && stats.next_cards_due > 0 && (
            <div className="text-center p-3 bg-muted rounded-lg">
              <p className="text-sm">
                <span className="font-medium text-primary">
                  {stats.next_cards_due}
                </span>{' '}
                cards ready for review
              </p>
            </div>
          )}
        </CardContent>
        <CardFooter className="flex gap-2">
          <Button
            variant="outline"
            className="flex-1"
            onClick={onBackToDeck}
          >
            {t('learning.backToDeck')}
          </Button>
          {stats.next_cards_due && stats.next_cards_due > 0 && (
            <Button className="flex-1" onClick={onContinue}>
              {t('learning.continueLearning')}
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          )}
        </CardFooter>
      </Card>
    </div>
  );
}


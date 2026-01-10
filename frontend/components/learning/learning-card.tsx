'use client';

import { useState, useEffect, useCallback } from 'react';
import { useTranslations } from 'next-intl';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Volume2 } from 'lucide-react';
import { useTTS } from '@/hooks/use-tts';
import { type Flashcard } from '@/lib/api';

const GRADE_BUTTONS = [
  { grade: 0, label: 'again', color: 'bg-red-500 hover:bg-red-600', interval: '<1m' },
  { grade: 3, label: 'hard', color: 'bg-orange-500 hover:bg-orange-600', interval: '<6m' },
  { grade: 4, label: 'good', color: 'bg-emerald-500 hover:bg-emerald-600', interval: '~10m' },
  { grade: 5, label: 'easy', color: 'bg-blue-500 hover:bg-blue-600', interval: '>1d' },
];

interface LearningCardProps {
  card: Flashcard;
  onReview: (cardId: string | number, grade: number, responseTimeMs: number) => void;
  cardIndex: number;
  totalCards: number;
  sourceLanguage?: string; // Language for front of card
  targetLanguage?: string; // Language for back of card
}

export function LearningCard({
  card,
  onReview,
  cardIndex,
  totalCards,
  sourceLanguage,
  targetLanguage,
}: LearningCardProps) {
  const t = useTranslations();
  const { speak, stop } = useTTS();
  const [showAnswer, setShowAnswer] = useState(false);
  const [startTime, setStartTime] = useState(Date.now());

  // Reset state when card changes
  useEffect(() => {
    setShowAnswer(false);
    setStartTime(Date.now());
    stop();
  }, [card.id, stop]);

  const handleShowAnswer = useCallback(() => {
    setShowAnswer(true);
  }, []);

  const handleGrade = useCallback(
    (grade: number) => {
      const responseTime = Date.now() - startTime;
      onReview(card.id, grade, responseTime);
    },
    [card.id, onReview, startTime]
  );

  const handleSpeakFront = useCallback(
    (text: string) => {
      speak(text, sourceLanguage);
    },
    [speak, sourceLanguage]
  );

  const handleSpeakBack = useCallback(
    (text: string) => {
      speak(text, targetLanguage);
    },
    [speak, targetLanguage]
  );

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyPress = (e: KeyboardEvent) => {
      if (!showAnswer && e.key === ' ') {
        e.preventDefault();
        handleShowAnswer();
      } else if (showAnswer) {
        const keyMap: Record<string, number> = { '1': 0, '2': 3, '3': 4, '4': 5 };
        if (keyMap[e.key] !== undefined) {
          handleGrade(keyMap[e.key]);
        }
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [showAnswer, handleShowAnswer, handleGrade]);

  const progress = ((cardIndex + 1) / totalCards) * 100;

  return (
    <div className="w-full max-w-2xl mx-auto space-y-6">
      {/* Progress */}
      <div className="space-y-2">
        <div className="flex justify-between text-sm text-muted-foreground">
          <span>
            {t('learning.cardsRemaining')}: {totalCards - cardIndex}
          </span>
          <span>
            {cardIndex + 1} / {totalCards}
          </span>
        </div>
        <Progress value={progress} className="h-2" />
      </div>

      {/* Card */}
      <Card className="overflow-hidden min-h-[400px] flex flex-col">
        <CardContent className="p-0 flex-1 flex flex-col">
          {/* Front */}
          <div className="p-8 text-center border-b bg-muted/30 flex-1 flex flex-col items-center justify-center">
            <div className="flex items-center justify-center gap-3">
              <h2 className="text-2xl sm:text-3xl font-medium">{card.front}</h2>
              <Button
                size="icon"
                variant="ghost"
                onClick={() => handleSpeakFront(card.front)}
                className="shrink-0"
              >
                <Volume2 className="h-5 w-5" />
              </Button>
            </div>
            {card.front_image_url && (
              <img
                src={card.front_image_url}
                alt="Front"
                className="mt-4 max-w-full h-auto rounded-lg max-h-64"
              />
            )}
          </div>

          {/* Back (shown when answer is revealed) */}
          {showAnswer && (
            <div className="p-8 text-center border-t bg-background flex-1 flex flex-col items-center justify-center">
              <div className="flex items-center justify-center gap-3">
                <h2 className="text-2xl sm:text-3xl font-medium">{card.back}</h2>
                <Button
                  size="icon"
                  variant="ghost"
                  onClick={() => handleSpeakBack(card.back)}
                  className="shrink-0"
                >
                  <Volume2 className="h-5 w-5" />
                </Button>
              </div>
              {card.back_image_url && (
                <img
                  src={card.back_image_url}
                  alt="Back"
                  className="mt-4 max-w-full h-auto rounded-lg max-h-64"
                />
              )}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Actions */}
      <div className="space-y-4">
        {!showAnswer ? (
          <Button
            onClick={handleShowAnswer}
            className="w-full h-12 text-lg"
            size="lg"
          >
            {t('learning.showAnswer')}
          </Button>
        ) : (
          <div className="space-y-3">
            <p className="text-center text-sm text-muted-foreground">
              {t('learning.howWell')}
            </p>
            <div className="grid grid-cols-4 sm:grid-cols-4 gap-2">
              {GRADE_BUTTONS.map((btn) => (
                <Button
                  key={btn.grade}
                  onClick={() => handleGrade(btn.grade)}
                  className={`${btn.color} text-white h-16 sm:h-20 flex flex-col gap-1`}
                  size="lg"
                >
                  <span className="font-semibold">{t(`learning.grades.${btn.label}`)}</span>
                  <span className="text-xs opacity-90">{btn.interval}</span>
                </Button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}


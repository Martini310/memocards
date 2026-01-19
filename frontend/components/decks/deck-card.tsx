'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { BookOpen, Layers, Play, Trash2, Edit } from 'lucide-react';
import { type Deck, type LearningStats } from '@/lib/api';

interface DeckCardProps {
  deck: Deck;
  stats?: LearningStats;
  onDelete?: (deckId: number | string) => void;
  onStudy?: (deckId: number | string) => void;
  onEdit?: (deck: Deck) => void;
}

export function DeckCard({ deck, stats, onDelete, onStudy, onEdit }: DeckCardProps) {
  const t = useTranslations();

  const learningTypeLabels: Record<string, string> = {
    language: t('deck.types.language'),
    definition: t('deck.types.definition'),
    qa: t('deck.types.qa'),
    concept: t('deck.types.concept'),
    quiz: t('deck.types.quiz'),
    custom: t('deck.types.custom'),
  };

  // Calculate progress if stats available
  const cardsStudied = Number(stats?.cards_studied ?? 0);
  const totalCards = Math.max(Number(stats?.total_cards ?? 0), 1);
  const progress = stats && ('cards_studied' in stats || 'total_cards' in stats)
    ? Math.round((cardsStudied / totalCards) * 100)
    : 0;

  return (
    <Card className="flex flex-col h-full hover:shadow-lg hover:border-indigo-200 dark:hover:border-indigo-700/50 hover:-translate-y-1 transition-all duration-300 group relative overflow-hidden bg-card dark:bg-card">
      {/* Official Badge - Top Right */}
      {deck.is_official && (
        <div className="absolute top-0 right-0 p-2">
          <Badge variant="secondary" className="bg-blue-50 text-blue-700 hover:bg-blue-100 border-blue-100 shadow-sm dark:bg-blue-900/30 dark:text-blue-300 dark:border-blue-800">
            Official
          </Badge>
        </div>
      )}

      <CardHeader className="pb-3 flex-none">
        <div className="space-y-2">
          <CardTitle className="text-xl leading-tight pr-12">
            <Link
              href={`/deck/${deck.id}`}
              className="font-bold text-foreground hover:text-indigo-600 dark:hover:text-indigo-400 transition-colors block"
            >
              {deck.title}
            </Link>
          </CardTitle>
          {deck.description ? (
            <CardDescription className="line-clamp-2 text-sm leading-relaxed text-muted-foreground">
              {deck.description}
            </CardDescription>
          ) : (
            <div className="h-5" />
          )}
        </div>
      </CardHeader>

      <CardContent className="flex-1 pb-4 flex flex-col justify-end gap-4">
        {/* Metadata Badges */}
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="outline" className="rounded-full px-3 py-0.5 bg-slate-50 text-slate-600 border-slate-200 font-medium dark:bg-slate-900/50 dark:text-slate-400 dark:border-slate-800">
            <Layers className="h-3 w-3 mr-1.5" />
            {deck.card_count} {t('deck.cards')}
          </Badge>
          <Badge variant="outline" className="rounded-full px-3 py-0.5 border-slate-200 text-slate-600 dark:border-slate-800 dark:text-slate-400">
            {learningTypeLabels[deck.type] || deck.type}
          </Badge>
        </div>

        {/* Progress Section */}
        {stats && 'cards_studied' in stats && 'total_cards' in stats && (
          <div className="space-y-2 mt-auto pt-2">
            <div className="flex justify-between items-end text-xs">
              <span className="text-muted-foreground font-medium">
                {stats.cards_studied}/{stats.total_cards} learned
              </span>
              {'due_today' in stats && stats.due_today && stats.due_today > 0 ? (
                <span className="text-orange-600 font-bold bg-orange-50 px-2 py-0.5 rounded-full dark:bg-orange-900/20 dark:text-orange-400">
                  {stats.due_today} {t('dashboard.dueToday').toLowerCase()}
                </span>
              ) : null}
            </div>
            {/* Gradient Progress Bar Override */}
            <Progress
              value={progress}
              className="h-2 bg-slate-100 dark:bg-slate-800 [&>div]:bg-gradient-to-r [&>div]:from-indigo-500 [&>div]:to-blue-500"
            />
          </div>
        )}
      </CardContent>

      <CardFooter className="pt-3 pb-4 px-6 border-t bg-slate-50/50 border-slate-100 dark:bg-slate-900/30 dark:border-slate-800 gap-2 flex-none">
        <Button
          size="default"
          onClick={() => onStudy?.(deck.id)}
          className="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm shadow-indigo-200 dark:shadow-none dark:bg-indigo-600 dark:hover:bg-indigo-500"
          disabled={deck.card_count === 0}
        >
          <Play className="h-4 w-4 mr-2" />
          {t('deck.study')}
        </Button>

        <div className="flex items-center gap-1 border-l pl-2 ml-1 border-slate-200 dark:border-slate-800">
          <Button
            size="icon"
            variant="ghost"
            asChild
            className="h-9 w-9 text-slate-500 hover:text-indigo-600 hover:bg-indigo-50 dark:text-slate-400 dark:hover:text-indigo-400 dark:hover:bg-indigo-950/50"
          >
            <Link href={`/deck/${deck.id}`} title="View Details">
              <BookOpen className="h-4 w-4" />
            </Link>
          </Button>

          {!deck.is_official && onEdit && (
            <Button
              size="icon"
              variant="ghost"
              onClick={() => onEdit(deck)}
              className="h-9 w-9 text-slate-500 hover:text-indigo-600 hover:bg-indigo-50 dark:text-slate-400 dark:hover:text-indigo-400 dark:hover:bg-indigo-950/50"
              title="Edit Deck"
            >
              <Edit className="h-4 w-4" />
            </Button>
          )}

          {!deck.is_official && onDelete && (
            <Button
              size="icon"
              variant="ghost"
              onClick={() => onDelete(deck.id)}
              className="h-9 w-9 text-slate-500 hover:text-red-600 hover:bg-red-50 dark:text-slate-400 dark:hover:text-red-400 dark:hover:bg-red-950/50"
              title="Delete Deck"
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          )}
        </div>
      </CardFooter>
    </Card>
  );
}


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
  onDelete?: (deckId: number) => void;
  onStudy?: (deckId: number) => void;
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
    <Card className="group hover:shadow-md transition-all duration-200 overflow-hidden">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="space-y-1 flex-1 min-w-0">
            <CardTitle className="text-lg truncate">
              <Link
                href={`/deck/${deck.id}`}
                className="hover:text-primary transition-colors"
              >
                {deck.title}
              </Link>
            </CardTitle>
            {deck.description && (
              <CardDescription className="line-clamp-2">
                {deck.description}
              </CardDescription>
            )}
          </div>
          {deck.is_official && (
            <Badge variant="secondary" className="ml-2 shrink-0">
              Official
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent className="pb-3">
        <div className="flex items-center gap-4 text-sm text-muted-foreground mb-3">
          <span className="flex items-center gap-1">
            <Layers className="h-4 w-4" />
            {deck.card_count} {t('deck.cards')}
          </span>
          <Badge variant="outline" className="text-xs">
            {learningTypeLabels[deck.type] || deck.type}
          </Badge>
        </div>

        {stats && 'cards_studied' in stats && 'total_cards' in stats && (
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-muted-foreground">
                {stats.cards_studied}/{stats.total_cards} learned
              </span>
              {'due_today' in stats && stats.due_today && stats.due_today > 0 && (
                <span className="text-primary font-medium">
                  {stats.due_today} {t('dashboard.dueToday').toLowerCase()}
                </span>
              )}
            </div>
            <Progress value={progress} className="h-1.5" />
          </div>
        )}
      </CardContent>
      <CardFooter className="pt-0 gap-2">
        <Button
          size="sm"
          onClick={() => onStudy?.(deck.id)}
          className="flex-1"
          disabled={deck.card_count === 0}
        >
          <Play className="h-4 w-4 mr-1" />
          {t('deck.study')}
        </Button>
        <Button
          size="sm"
          variant="outline"
          asChild
        >
          <Link href={`/deck/${deck.id}`}>
            <BookOpen className="h-4 w-4" />
          </Link>
        </Button>
        {!deck.is_official && onEdit && (
          <Button
            size="sm"
            variant="ghost"
            onClick={() => onEdit(deck)}
          >
            <Edit className="h-4 w-4" />
          </Button>
        )}
        {!deck.is_official && onDelete && (
          <Button
            size="sm"
            variant="ghost"
            onClick={() => onDelete(deck.id)}
            className="text-destructive hover:text-destructive"
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        )}
      </CardFooter>
    </Card>
  );
}


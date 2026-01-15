'use client';

import { useState, useEffect } from 'react';
import { useTranslations } from 'next-intl';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Loader2 } from 'lucide-react';
import { type Deck } from '@/lib/api';

const LEARNING_TYPES = ['language', 'definition', 'qa', 'concept', 'quiz', 'custom'];
const LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'pl', name: 'Polski' },
  { code: 'de', name: 'Deutsch' },
  { code: 'fr', name: 'Français' },
  { code: 'es', name: 'Español' },
  { code: 'it', name: 'Italiano' },
];

interface CreateDeckDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (data: Partial<Deck>) => Promise<void>;
  loading?: boolean;
  deck?: Deck | null;
}

export function CreateDeckDialog({
  open,
  onOpenChange,
  onSubmit,
  loading = false,
  deck = null,
}: CreateDeckDialogProps) {
  const t = useTranslations();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    type: 'custom',
    source_language: '',
    target_language: '',
    is_public: false,
  });

  // Populate form when editing
  useEffect(() => {
    if (deck && open) {
      setFormData({
        title: deck.title || '',
        description: deck.description || '',
        type: deck.type || 'custom',
        source_language: deck.source_language || '',
        target_language: deck.target_language || '',
        is_public: deck.is_public || false,
      });
    } else if (!deck && open) {
      // Reset form when creating new deck
      setFormData({
        title: '',
        description: '',
        type: 'custom',
        source_language: '',
        target_language: '',
        is_public: false,
      });
    }
  }, [deck, open]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    // Map type to deck_type for backend
    const submitData = {
      ...formData,
      deck_type: formData.type,
    };
    delete (submitData as any).type;
    await onSubmit(submitData);
    // Reset form on success only if creating (not editing)
    if (!loading && !deck) {
      setFormData({
        title: '',
        description: '',
        type: 'custom',
        source_language: '',
        target_language: '',
        is_public: false,
      });
    }
  };

  const isEditMode = !!deck;

  const isLanguageType = formData.type === 'language';

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[425px]">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>{isEditMode ? t('deck.edit') : t('dashboard.createDeck')}</DialogTitle>
            <DialogDescription>
              {isEditMode ? 'Edit deck details.' : 'Create a new deck to organize your flashcards.'}
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="title">{t('deck.title')}</Label>
              <Input
                id="title"
                value={formData.title}
                onChange={(e) =>
                  setFormData({ ...formData, title: e.target.value })
                }
                placeholder="e.g., Spanish Vocabulary"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="description">{t('deck.description')}</Label>
              <Textarea
                id="description"
                value={formData.description}
                onChange={(e) =>
                  setFormData({ ...formData, description: e.target.value })
                }
                placeholder="Optional description..."
                rows={3}
              />
            </div>
            <div className="space-y-2">
              <Label>{t('deck.type')}</Label>
              <Select
                value={formData.type}
                onValueChange={(value) =>
                  setFormData({ ...formData, type: value })
                }
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {LEARNING_TYPES.map((type) => (
                    <SelectItem key={type} value={type}>
                      {t(`deck.types.${type}`)}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            {isLanguageType && (
              <>
                <div className="space-y-2">
                  <Label>{t('deck.sourceLanguage')}</Label>
                  <Select
                    value={formData.source_language}
                    onValueChange={(value) =>
                      setFormData({ ...formData, source_language: value })
                    }
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select language" />
                    </SelectTrigger>
                    <SelectContent>
                      {LANGUAGES.map((lang) => (
                        <SelectItem key={lang.code} value={lang.code}>
                          {lang.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>{t('deck.targetLanguage')}</Label>
                  <Select
                    value={formData.target_language}
                    onValueChange={(value) =>
                      setFormData({ ...formData, target_language: value })
                    }
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select language" />
                    </SelectTrigger>
                    <SelectContent>
                      {LANGUAGES.map((lang) => (
                        <SelectItem key={lang.code} value={lang.code}>
                          {lang.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </>
            )}
            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <input
                  type="checkbox"
                  id="is_public"
                  checked={formData.is_public}
                  onChange={(e) =>
                    setFormData({ ...formData, is_public: e.target.checked })
                  }
                  className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                />
                <Label htmlFor="is_public" className="cursor-pointer">
                  {t('deck.makePublic') || 'Make this deck public'}
                </Label>
              </div>
              <p className="text-xs text-muted-foreground">
                {t('deck.publicDescription') || 'Public decks can be discovered and copied by other users'}
              </p>
            </div>
          </div>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
            >
              {t('common.cancel')}
            </Button>
            <Button type="submit" disabled={loading || !formData.title}>
              {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              {isEditMode ? t('common.save') : t('common.create')}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}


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
import { Loader2 } from 'lucide-react';
import type { Flashcard } from '@/lib/api';

interface CardFormData {
  front: string;
  back: string;
  imageUrl?: string;
  context?: string;
}

interface CreateCardDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (data: CardFormData) => Promise<void>;
  loading?: boolean;
  card?: Flashcard | null;
}

export function CreateCardDialog({
  open,
  onOpenChange,
  onSubmit,
  loading = false,
  card = null,
}: CreateCardDialogProps) {
  const t = useTranslations();
  const [formData, setFormData] = useState<CardFormData>({
    front: '',
    back: '',
    imageUrl: '',
    context: '',
  });

  // Populate form when editing
  useEffect(() => {
    if (card && open) {
      setFormData({
        front: card.front || '',
        back: card.back || '',
        imageUrl: card.front_image_url || card.image_path || '',
        context: card.metadata?.context || '',
      });
    } else if (!card && open) {
      // Reset form when creating new card
      setFormData({
        front: '',
        back: '',
        imageUrl: '',
        context: '',
      });
    }
  }, [card, open]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await onSubmit(formData);
    // Reset form on success
    if (!loading && !card) {
      setFormData({
        front: '',
        back: '',
        imageUrl: '',
        context: '',
      });
    }
  };

  const isEditMode = !!card;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[600px] max-h-[90vh] overflow-y-auto">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>{isEditMode ? t('card.editCard') : t('card.createCard')}</DialogTitle>
            <DialogDescription>
              {isEditMode ? 'Edit the card details.' : 'Create a new card for this deck.'}
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="front">{t('card.front')}</Label>
              <Input
                id="front"
                value={formData.front}
                onChange={(e) => setFormData({ ...formData, front: e.target.value })}
                placeholder="Front side"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="back">{t('card.back')}</Label>
              <Textarea
                id="back"
                value={formData.back}
                onChange={(e) => setFormData({ ...formData, back: e.target.value })}
                placeholder="Back side"
                rows={4}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="imageUrl">{t('card.imageUrl')}</Label>
              <Input
                id="imageUrl"
                type="url"
                value={formData.imageUrl}
                onChange={(e) => setFormData({ ...formData, imageUrl: e.target.value })}
                placeholder={t('card.imageUrlPlaceholder')}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="context">{t('card.context')}</Label>
              <Textarea
                id="context"
                value={formData.context}
                onChange={(e) => setFormData({ ...formData, context: e.target.value })}
                placeholder={t('card.contextPlaceholder')}
                rows={3}
              />
            </div>
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              {t('common.cancel')}
            </Button>
            <Button type="submit" disabled={loading || !formData.front || !formData.back}>
              {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              {isEditMode ? t('common.save') : t('common.create')}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

'use client';

import { useState } from 'react';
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
import { Loader2, Upload } from 'lucide-react';
import { api, type Deck } from '@/lib/api';
import { useAuth } from '@/components/providers/auth-provider';
import { toast } from 'sonner';

interface ImportDeckDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess?: (deck: Deck) => void;
}

export function ImportDeckDialog({
  open,
  onOpenChange,
  onSuccess,
}: ImportDeckDialogProps) {
  const t = useTranslations();
  const { user } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    is_public: false,
    is_official: false,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const isAdmin = (user as any)?.role === 'admin';

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      if (!selectedFile.name.endsWith('.csv')) {
        setError(t('deck.import.invalidFileType'));
        return;
      }
      setFile(selectedFile);
      setError(null);
      // Auto-fill title from filename if empty
      if (!formData.title) {
        const nameWithoutExt = selectedFile.name.replace(/\.csv$/i, '');
        setFormData({ ...formData, title: nameWithoutExt });
      }
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      setError(t('deck.import.noFileSelected'));
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const deck = await api.importDeck(
        file,
        formData.title,
        formData.description || undefined,
        formData.is_public,
        formData.is_official && isAdmin
      );
      toast.success(t('deck.import.success'));
      setFile(null);
      setFormData({
        title: '',
        description: '',
        is_public: false,
        is_official: false,
      });
      onOpenChange(false);
      if (onSuccess) {
        onSuccess(deck);
      }
    } catch (err: any) {
      setError(err.message || t('deck.import.error'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[500px]">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>{t('deck.import.title')}</DialogTitle>
            <DialogDescription>
              {t('deck.import.description')}
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-4 py-4">
            <div className="space-y-2">
              <Label htmlFor="file">{t('deck.import.selectFile')}</Label>
              <div className="flex items-center gap-2">
                <Input
                  id="file"
                  type="file"
                  accept=".csv"
                  onChange={handleFileChange}
                  className="flex-1"
                />
                {file && (
                  <span className="text-sm text-muted-foreground">
                    {file.name}
                  </span>
                )}
              </div>
              <p className="text-xs text-muted-foreground">
                {t('deck.import.fileFormat')}
              </p>
            </div>

            <div className="space-y-2">
              <Label htmlFor="title">{t('deck.title')}</Label>
              <Input
                id="title"
                value={formData.title}
                onChange={(e) =>
                  setFormData({ ...formData, title: e.target.value })
                }
                placeholder={t('deck.import.titlePlaceholder')}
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
                placeholder={t('deck.import.descriptionPlaceholder')}
                rows={3}
              />
            </div>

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
                  {t('deck.makePublic')}
                </Label>
              </div>
              <p className="text-xs text-muted-foreground">
                {t('deck.publicDescription')}
              </p>
            </div>

            {isAdmin && (
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="is_official"
                    checked={formData.is_official}
                    onChange={(e) =>
                      setFormData({ ...formData, is_official: e.target.checked })
                    }
                    className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                  />
                  <Label htmlFor="is_official" className="cursor-pointer">
                    {t('deck.import.makeOfficial')}
                  </Label>
                </div>
                <p className="text-xs text-muted-foreground">
                  {t('deck.import.officialDescription')}
                </p>
              </div>
            )}

            {error && (
              <div className="text-sm text-destructive bg-destructive/10 p-2 rounded">
                {error}
              </div>
            )}
          </div>
          <DialogFooter>
            <Button
              type="button"
              variant="outline"
              onClick={() => onOpenChange(false)}
              disabled={loading}
            >
              {t('common.cancel')}
            </Button>
            <Button type="submit" disabled={loading || !file || !formData.title}>
              {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
              <Upload className="mr-2 h-4 w-4" />
              {t('deck.import.import')}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}

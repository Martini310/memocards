'use client';

import { useCallback } from 'react';
import { api } from '@/lib/api';

/**
 * Hook for Text-to-Speech functionality
 * Falls back to browser TTS if backend audio is unavailable
 */
export function useTTS() {
  const speak = useCallback(async (text: string, language = 'en') => {
    // Try to use browser TTS first (faster, no network)
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = language;
      utterance.rate = 0.9;
      utterance.pitch = 1;
      window.speechSynthesis.speak(utterance);
      return;
    }

    // Fallback: try to get audio from backend
    try {
      const response = await api.generateTTS(text, language);
      if (response.audio_url) {
        const audio = new Audio(response.audio_url);
        audio.play().catch(() => {
          // If audio fails, silently fail
        });
      }
    } catch (error) {
      // Silently fail if TTS is unavailable
      console.warn('TTS unavailable:', error);
    }
  }, []);

  const stop = useCallback(() => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  }, []);

  return { speak, stop };
}


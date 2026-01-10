'use client';

import { useCallback } from 'react';
import { api } from '@/lib/api';

/**
 * Hook for Text-to-Speech functionality
 * Falls back to browser TTS if backend audio is unavailable
 */
export function useTTS() {
  const speak = useCallback(async (text: string, language?: string) => {
    // Try to use browser TTS first (faster, no network)
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      // Use provided language or let browser auto-detect
      if (language) {
        utterance.lang = language;
      }
      utterance.rate = 0.9;
      utterance.pitch = 1;
      window.speechSynthesis.speak(utterance);
      return;
    }

    // Fallback: try to get audio from backend
    try {
      const response = await api.generateTTS(text, language);
      // Backend returns audio_path, which needs to be converted to full URL
      const audioPath = response.audio_path || response.audio_url;
      if (audioPath && !response.use_browser_tts) {
        // Construct full URL for audio file
        const audioUrl = audioPath.startsWith('http')
          ? audioPath
          : `${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/uploads/${audioPath}`;
        const audio = new Audio(audioUrl);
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


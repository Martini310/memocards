/**
 * Centralized API client for FastAPI backend
 * Handles authentication, error handling, and typed responses
 */

const API_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
const API_BASE = `${API_URL}/api/v1`;

import tokenStore from './token';

// Types
export interface User {
  id: number;
  email: string;
  name: string;
  language_preference: string;
  role?: 'user' | 'admin';
  is_premium?: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
  // Backend may return a refresh token for rotation
  refresh_token?: string;
}

export interface Deck {
  id: string | number;
  title: string;
  description?: string;
  type: string;
  source_language?: string;
  target_language?: string;
  card_count: number;
  is_official: boolean;
  is_public: boolean;
  created_at: string;
  updated_at: string;
}

export interface Flashcard {
  id: string | number;
  deck_id: string | number;
  front: string;
  back: string;
  front_image_url?: string;
  back_image_url?: string;
  front_audio_url?: string;
  back_audio_url?: string;
  image_path?: string;
  audio_path?: string;
  metadata?: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface LearningSession {
  new_cards: Flashcard[];
  review_cards: Flashcard[];
}

export interface LearningStats {
  total_due?: number;
  deck_id?: string | number;
  new_cards_count?: number;
  review_cards_count?: number;
  mastered_cards_count?: number;
  // Optional fields returned by various endpoints
  cards_studied?: number;
  total_cards?: number;
  due_today?: number;
  due_count?: number;
}

export interface ReviewRequest {
  card_id: string | number;
  grade: number;
  response_time_ms: number;
}

class ApiClient {
  private baseURL: string;

  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    // Normalize headers into a Headers instance so we can call .set()
    const headers = new Headers(options.headers as HeadersInit | undefined);
    if (!headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }

    // Attach access token if present
    const token = typeof window !== 'undefined' ? tokenStore.getAccessToken() : null;
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }

    const doFetch = async () =>
      fetch(`${this.baseURL}${endpoint}`, {
        ...options,
        headers,
      });

    let response = await doFetch();

    // Try to refresh once on 401
    if (response.status === 401) {
      const refreshToken = typeof window !== 'undefined' ? tokenStore.getRefreshToken() : null;
      if (refreshToken) {
        try {
          const refreshed = await this.refresh(refreshToken);
          // update tokens in tokenStore
          tokenStore.setAccessToken(refreshed.access_token);
          tokenStore.setRefreshToken(refreshed.refresh_token || null);

          // retry original request with new token
          headers.set('Authorization', `Bearer ${refreshed.access_token}`);
          response = await doFetch();
        } catch (e) {
          // fall through to unauthorized handling
        }
      }
    }

    // Unauthorized after refresh attempt
    if (response.status === 401) {
      const errBody = await response.json().catch(() => ({}));
      const msg = errBody?.detail || 'Unauthorized';
      const err: any = new Error(msg);
      err.status = 401;
      throw err;
    }

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      const err: any = new Error(error.detail || `HTTP error! status: ${response.status}`);
      err.status = response.status;
      throw err;
    }

    return response.json();
  }

  // Auth endpoints
  async register(data: {
    email: string;
    password: string;
    name: string;
    language_preference?: string;
  }): Promise<AuthResponse> {
    return this.request<AuthResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async login(data: { email: string; password: string }): Promise<AuthResponse> {
    return this.request<AuthResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Refresh access token using a refresh token
  async refresh(refreshToken: string): Promise<{ access_token: string; refresh_token?: string; user: User }> {
    // Use raw fetch to avoid recursion via request()
    const res = await fetch(`${this.baseURL}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Refresh failed' }));
      const e: any = new Error(err.detail || 'Refresh failed');
      e.status = res.status;
      throw e;
    }

    return res.json();
  }

  async logout(refreshToken: string): Promise<boolean> {
    try {
      await this.request('/auth/logout', {
        method: 'POST',
        body: JSON.stringify({ refresh_token: refreshToken }),
      });
      return true;
    } catch (e) {
      return false;
    }
  }

  async getMe(): Promise<User> {
    return this.request<User>('/auth/me');
  }

  async updateMe(data: Partial<User>): Promise<User> {
    return this.request<User>('/auth/me', {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
  }

  // Deck endpoints
  async getMyDecks(limit = 100, skip = 0): Promise<{ decks: Deck[] }> {
    const raw = await this.request<any>(`/decks?limit=${limit}&skip=${skip}`);
    const decksRaw = raw?.decks || [];
    const decks: Deck[] = decksRaw.map((d: any) => ({
      id: d.id,
      title: d.title,
      description: d.description,
      type: d.deck_type || d.type || 'custom',
      source_language: d.source_language,
      target_language: d.target_language,
      card_count: d.card_count,
      is_official: d.is_official || false,
      is_public: d.is_public || false,
      created_at: d.created_at,
      updated_at: d.updated_at,
    }));
    return { decks };
  }

  async getDeck(id: string | number): Promise<Deck> {
    const raw = await this.request<any>(`/decks/${id}`);
    return {
      id: raw.id,
      title: raw.title,
      description: raw.description,
      type: raw.deck_type || raw.type || 'custom',
      source_language: raw.source_language,
      target_language: raw.target_language,
      card_count: raw.card_count,
      is_official: raw.is_official || false,
      is_public: raw.is_public || false,
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async createDeck(data: Partial<Deck>): Promise<Deck> {
    const payload: any = {
      ...data,
      deck_type: (data as any).type || (data as any).deck_type || 'custom',
    };
    delete payload.type;
    const raw = await this.request<any>('/decks', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    return {
      id: raw.id,
      title: raw.title,
      description: raw.description,
      type: raw.deck_type || raw.type || 'custom',
      source_language: raw.source_language,
      target_language: raw.target_language,
      card_count: raw.card_count,
      is_official: raw.is_official || false,
      is_public: raw.is_public || false,
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async updateDeck(id: string | number, data: Partial<Deck>): Promise<Deck> {
    return this.request<Deck>(`/decks/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteDeck(id: string | number): Promise<void> {
    return this.request<void>(`/decks/${id}`, {
      method: 'DELETE',
    });
  }

  async getOfficialDecks(): Promise<Deck[]> {
    const raw = await this.request<any[]>('/decks/official');
    return raw.map((d: any) => ({
      id: d.id,
      title: d.title,
      description: d.description,
      type: d.deck_type || d.type || 'custom',
      source_language: d.source_language,
      target_language: d.target_language,
      card_count: d.card_count,
      is_official: d.is_official || false,
      is_public: d.is_public || false,
      created_at: d.created_at,
      updated_at: d.updated_at,
    }));
  }

  async getPublicDecks(limit = 100, skip = 0): Promise<Deck[]> {
    const raw = await this.request<any[]>(
      `/decks/public?limit=${limit}&skip=${skip}`
    );
    return raw.map((d: any) => ({
      id: d.id,
      title: d.title,
      description: d.description,
      type: d.deck_type || d.type || 'custom',
      source_language: d.source_language,
      target_language: d.target_language,
      card_count: d.card_count,
      is_official: d.is_official || false,
      is_public: d.is_public || false,
      created_at: d.created_at,
      updated_at: d.updated_at,
    }));
  }

  async copyDeck(id: string | number): Promise<Deck> {
    const raw = await this.request<any>(`/decks/${id}/copy`, {
      method: 'POST',
    });
    return {
      id: raw.id,
      title: raw.title,
      description: raw.description,
      type: raw.deck_type || raw.type || 'custom',
      source_language: raw.source_language,
      target_language: raw.target_language,
      card_count: raw.card_count,
      is_official: raw.is_official || false,
      is_public: raw.is_public || false,
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async importDeck(
    file: File,
    title: string,
    description?: string,
    isPublic: boolean = false,
    isOfficial: boolean = false
  ): Promise<Deck> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    if (description) {
      formData.append('description', description);
    }
    formData.append('is_public', String(isPublic));
    formData.append('is_official', String(isOfficial));

    const token = typeof window !== 'undefined' ? tokenStore.getAccessToken() : null;
    const headers: HeadersInit = {};
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }
    // Don't set Content-Type for FormData - browser will set it with boundary

    const response = await fetch(`${this.baseURL}/decks/import`, {
      method: 'POST',
      headers,
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Import failed' }));
      throw new Error(error.detail || 'Import failed');
    }

    const raw = await response.json();
    return {
      id: raw.id,
      title: raw.title,
      description: raw.description,
      type: raw.deck_type || raw.type || 'custom',
      source_language: raw.source_language,
      target_language: raw.target_language,
      card_count: raw.card_count,
      is_official: raw.is_official || false,
      is_public: raw.is_public || false,
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async exportDeck(deckId: string | number): Promise<Blob> {
    const token = typeof window !== 'undefined' ? tokenStore.getAccessToken() : null;
    const headers: HeadersInit = {};
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${this.baseURL}/decks/${deckId}/export`, {
      method: 'GET',
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Export failed' }));
      throw new Error(error.detail || 'Export failed');
    }

    return await response.blob();
  }

  // Card endpoints
  async getDeckCards(deckId: string | number): Promise<{ cards: Flashcard[] }> {
    // Normalize backend fields (some APIs return front_content/back_content)
    const raw = await this.request<any>(`/cards/deck/${deckId}`);
    const cardsRaw = raw?.cards || [];
    const cards: Flashcard[] = cardsRaw.map((c: any) => ({
      id: c.id,
      deck_id: c.deck_id,
      front: c.front ?? c.front_content ?? c.front_text ?? '',
      back: c.back ?? c.back_content ?? c.back_text ?? '',
      front_image_url: c.front_image_url ?? c.image_path ?? undefined,
      back_image_url: c.back_image_url ?? c.image_path ?? undefined,
      front_audio_url: c.front_audio_url ?? c.audio_path ?? undefined,
      back_audio_url: c.back_audio_url ?? c.audio_path ?? undefined,
      image_path: c.image_path,
      audio_path: c.audio_path,
      metadata: c.metadata || {},
      created_at: c.created_at,
      updated_at: c.updated_at,
    }));

    return { cards };
  }

  async getCard(id: string | number): Promise<Flashcard> {
    const raw = await this.request<any>(`/cards/${id}`);
    return {
      id: raw.id,
      deck_id: raw.deck_id,
      front: raw.front_content || raw.front || '',
      back: raw.back_content || raw.back || '',
      front_image_url: raw.image_path,
      back_image_url: raw.image_path,
      front_audio_url: raw.audio_path,
      back_audio_url: raw.audio_path,
      image_path: raw.image_path,
      audio_path: raw.audio_path,
      metadata: raw.metadata || {},
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async createCard(deckId: string | number, data: Partial<Flashcard> & Record<string, any>): Promise<Flashcard> {
    // Normalize front/back -> front_content/back_content to satisfy backend validation
    // Also handle image_url -> image_path
    const metadata: Record<string, any> = {};
    if ((data as any).context) {
      metadata.context = (data as any).context;
    }
    
    const payload: any = {
      front_content: (data as any).front ?? (data as any).front_content,
      back_content: (data as any).back ?? (data as any).back_content,
      image_path: (data as any).imageUrl ?? (data as any).image_path ?? (data as any).front_image_url,
      metadata: Object.keys(metadata).length > 0 ? metadata : (data.metadata || {}),
    };

    const raw = await this.request<any>(`/cards/deck/${deckId}`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    
    return {
      id: raw.id,
      deck_id: raw.deck_id,
      front: raw.front_content || raw.front || '',
      back: raw.back_content || raw.back || '',
      front_image_url: raw.image_path,
      back_image_url: raw.image_path,
      front_audio_url: raw.audio_path,
      back_audio_url: raw.audio_path,
      image_path: raw.image_path,
      audio_path: raw.audio_path,
      metadata: raw.metadata || {},
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async createCardsBulk(
    deckId: string | number,
    cards: Partial<Flashcard>[]
  ): Promise<{ cards: Flashcard[] }> {
    const payloadCards = cards.map((c: any) => ({
      ...c,
      front_content: c.front ?? c.front_content,
      back_content: c.back ?? c.back_content,
    }));

    return this.request<{ cards: Flashcard[] }>(`/cards/deck/${deckId}/bulk`, {
      method: 'POST',
      body: JSON.stringify({ cards: payloadCards }),
    });
  }

  async updateCard(id: string | number, data: Partial<Flashcard> & Record<string, any>): Promise<Flashcard> {
    // Normalize front/back -> front_content/back_content
    // Also handle image_url -> image_path
    const metadata: Record<string, any> = { ...(data.metadata || {}) };
    if ((data as any).context) {
      metadata.context = (data as any).context;
    }
    
    const payload: any = {};
    if ((data as any).front !== undefined || (data as any).front_content !== undefined) {
      payload.front_content = (data as any).front ?? (data as any).front_content;
    }
    if ((data as any).back !== undefined || (data as any).back_content !== undefined) {
      payload.back_content = (data as any).back ?? (data as any).back_content;
    }
    if ((data as any).imageUrl !== undefined || (data as any).image_path !== undefined || (data as any).front_image_url !== undefined) {
      payload.image_path = (data as any).imageUrl ?? (data as any).image_path ?? (data as any).front_image_url;
    }
    if (Object.keys(metadata).length > 0) {
      payload.metadata = metadata;
    }

    const raw = await this.request<any>(`/cards/${id}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    });
    
    return {
      id: raw.id,
      deck_id: raw.deck_id,
      front: raw.front_content || raw.front || '',
      back: raw.back_content || raw.back || '',
      front_image_url: raw.image_path,
      back_image_url: raw.image_path,
      front_audio_url: raw.audio_path,
      back_audio_url: raw.audio_path,
      image_path: raw.image_path,
      audio_path: raw.audio_path,
      metadata: raw.metadata || {},
      created_at: raw.created_at,
      updated_at: raw.updated_at,
    };
  }

  async deleteCard(id: string | number): Promise<void> {
    return this.request<void>(`/cards/${id}`, {
      method: 'DELETE',
    });
  }

  // Learning endpoints
  async getSession(
    deckId: string | number,
    newCardsLimit = 10
  ): Promise<LearningSession> {
    const raw = await this.request<any>(
      `/learning/session/${deckId}?new_cards_limit=${newCardsLimit}`
    );

    const mapCard = (c: any) => ({
      id: c.id,
      deck_id: c.deck_id,
      front: c.front ?? c.front_content ?? c.front_text ?? '',
      back: c.back ?? c.back_content ?? c.back_text ?? '',
      front_image_url: c.front_image_url ?? c.image_path ?? undefined,
      back_image_url: c.back_image_url ?? c.image_path ?? undefined,
      front_audio_url: c.front_audio_url ?? c.audio_path ?? undefined,
      back_audio_url: c.back_audio_url ?? c.audio_path ?? undefined,
      created_at: c.created_at,
      updated_at: c.updated_at,
    });

    return {
      new_cards: (raw.new_cards || []).map(mapCard),
      review_cards: (raw.review_cards || []).map(mapCard),
    } as LearningSession;
  }

  async reviewCard(data: ReviewRequest): Promise<void> {
    return this.request<void>('/learning/review', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getDueCount(deckId?: string | number): Promise<LearningStats> {
    const params = deckId ? `?deck_id=${deckId}` : '';
    return this.request<LearningStats>(`/learning/due-count${params}`);
  }

  async getDeckStats(deckId: string | number): Promise<LearningStats> {
    return this.request<LearningStats>(`/learning/stats/${deckId}`);
  }

  async getAllStats(): Promise<LearningStats> {
    return this.request<LearningStats>('/learning/stats');
  }

  // TTS endpoints
  async generateTTS(
    text: string,
    language?: string, // Optional - backend will auto-detect if not provided
    deckLanguage?: string // Optional deck language hint
  ): Promise<{ audio_url?: string; audio_path?: string; use_browser_tts: boolean; detected_language?: string }> {
    const body: any = { text };
    if (language) body.language = language;
    if (deckLanguage) body.deck_language = deckLanguage;

    return this.request<{ audio_url?: string; audio_path?: string; use_browser_tts: boolean; detected_language?: string }>('/tts/generate', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }

  async generateTTSForCard(
    cardId: string | number,
    side: 'front' | 'back',
    language?: string // Optional - backend will auto-detect based on deck and content
  ): Promise<{ audio_url?: string; audio_path?: string; use_browser_tts: boolean; detected_language?: string }> {
    const body: any = { card_id: cardId, side };
    if (language) body.language = language;

    return this.request<{ audio_url?: string; audio_path?: string; use_browser_tts: boolean; detected_language?: string }>('/tts/card', {
      method: 'POST',
      body: JSON.stringify(body),
    });
  }
}

export const api = new ApiClient(API_BASE);


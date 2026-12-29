/**
 * Centralized environment-based configuration for the frontend.
 * API URLs are never hardcoded across components.
 */
const rawBaseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? 'http://localhost:8000';

export const env = {
  apiBaseUrl: rawBaseUrl.trim().replace(/\/+$/, ''),
  appName: (import.meta.env.VITE_APP_NAME as string | undefined) ?? 'DukaanBoost AI',
  appPhase: (import.meta.env.VITE_APP_PHASE as string | undefined) ?? 'Phase 1 Foundation',
  tagline: 'Your AI Growth Team for Smarter Business.',
  firebaseApiKey: import.meta.env.VITE_FIREBASE_API_KEY as string | undefined,
  firebaseAuthDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN as string | undefined,
  firebaseProjectId: import.meta.env.VITE_FIREBASE_PROJECT_ID as string | undefined,
  firebaseAppId: import.meta.env.VITE_FIREBASE_APP_ID as string | undefined,
} as const;

import { initializeApp, FirebaseApp } from 'firebase/app';
import { getAuth, Auth } from 'firebase/auth';
import { env } from '@/config/env';

const firebaseConfig = {
  apiKey: env.firebaseApiKey,
  authDomain: env.firebaseAuthDomain,
  projectId: env.firebaseProjectId,
  appId: env.firebaseAppId,
};

// Initialize Firebase gracefully
let app: FirebaseApp | undefined;
let auth: Auth | any = null;

try {
  if (firebaseConfig.apiKey && firebaseConfig.apiKey !== "undefined") {
    app = initializeApp(firebaseConfig);
    auth = getAuth(app);
  } else {
    console.error("Firebase config is missing API key. Authentication features will be unavailable.");
  }
} catch (error) {
  console.error("Firebase initialization failed:", error);
}

export { app, auth };


# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Calendarly is a Flutter mobile calendar application using Firebase for backend services (auth and database). Built with Dart, targeting Android and iOS.

## Common Commands

```bash
flutter pub get          # Install dependencies
flutter run              # Run on connected device/emulator
flutter test             # Run all tests
flutter test test/widget_test.dart  # Run a single test file
flutter analyze          # Lint / static analysis
dart format lib/         # Format code
flutter build apk        # Build Android APK
flutter build ios        # Build iOS
```

## Architecture

**Entry point:** `lib/main.dart` — initializes Firebase, configures MaterialApp with routes and a custom blue theme (`#0d8cd6`).

**Routes:**
- `/register` → `RegisterWithEmail` (default/initial route)
- `/home` → `HomePage` (calendar + tasks view)
- `/add_event` → `AddEvent` (event creation form)

**Directory layout:**
- `lib/Pages/` — Screen widgets (home, login, register, add_event)
- `lib/Widgets/` — Reusable widgets (calendar)
- `lib/Firebase/` — Firebase service classes (auth, database)
- `lib/event_model.dart` — Event data model with JSON serialization

**Auth flow:** `lib/Firebase/auth.dart` provides email/password registration, email/password login, Google Sign-In, and sign-out — all via Firebase Auth. Login/register pages navigate to HomePage on success.

**Database:** `lib/Firebase/database_service.dart` uses Cloud Firestore with an `events` collection. Event CRUD operations are not yet fully implemented.

**State management:** Basic `setState` — no Provider, BLoC, or other state management library.

## Conventions

- **File names:** snake_case (`home_page.dart`)
- **Class names:** PascalCase (`HomePage`, `LoginScreen`)
- **Pages:** StatefulWidget pattern with Scaffold
- **UI:** Material Design with Google Fonts (Bree Serif for headers), gradient backgrounds
- **Form validation:** Uses `form_field_validator` and `email_validator` packages

## Firebase

- Project ID: `calendarly-99572`
- Android package: `example.calendarly`
- Config: `android/app/google-services.json`
- SDK constraints: Flutter `>=2.7.0 <3.0.0`, Android minSdk 21, targetSdk 28

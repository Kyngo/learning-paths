---
title: "PWA Fundamentals"
weight: 1
---

## What Makes a Progressive Web App

A Progressive Web App is a web application that uses modern browser APIs and a strategic design approach to deliver a native-app-like experience. The term was coined by Alex Russell and Frances Berriman in 2015, but the underlying principles are rooted in the web's core strengths: linkability, discoverability, and universal access.

A PWA is not a framework or a specific technology. It is a set of characteristics:

| Characteristic | Meaning |
|---------------|---------|
| **Progressive** | Works for every user regardless of browser, using progressive enhancement |
| **Responsive** | Adapts to any form factor — phone, tablet, desktop |
| **Connectivity-independent** | Functions offline or on unreliable networks via service workers |
| **App-like** | Feels like a native app with app-shell architecture and smooth interactions |
| **Fresh** | Always up to date thanks to service worker update mechanisms |
| **Safe** | Served over HTTPS to prevent snooping and content tampering |
| **Discoverable** | Identifiable as an "application" by search engines via the web app manifest |
| **Re-engageable** | Supports push notifications to bring users back |
| **Installable** | Users can add it to their home screen without an app store |
| **Linkable** | Shareable via URL with zero installation friction |

### Installation and Offline Behaviour

The app in this path combines three web platform building blocks:

1. **HTTPS** — the entire origin must be served over a secure connection (localhost is exempted for development).
2. **A web app manifest** — a JSON file that describes the application to the browser.
3. **A service worker** — add one when you want to handle network requests or support offline use.

---

## The Web App Manifest

The manifest is a JSON file (conventionally `manifest.json` or `manifest.webmanifest`) linked from every HTML page:

```html
<link rel="manifest" href="/manifest.webmanifest">
```

### Minimal Manifest

```json
{
  "name": "My Progressive App",
  "short_name": "MyApp",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#1a73e8",
  "icons": [
    {
      "src": "/icons/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/icons/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

### Key Manifest Fields

| Field | Required | Purpose |
|-------|----------|---------|
| `name` | One of `name` or `short_name` | Full application name shown during install |
| `short_name` | One of `name` or `short_name` | Short label for space-constrained surfaces |
| `start_url` | Yes | URL opened when the user launches the installed app |
| `display` | Yes | Controls installed presentation. See the supported modes for Chrome install promotion below. |
| `background_color` | Recommended | Splash screen background while the app loads |
| `theme_color` | Recommended | Browser toolbar colour / OS status bar tint |
| `icons` | Yes | Array of icon objects; at minimum 192×192 and 512×512 |
| `scope` | Optional | URL scope that constrains navigation within the app |
| `description` | Optional | Used by app stores and install prompts |
| `screenshots` | Optional | Rich install UI on Android (richer install dialog) |

### Display Modes

```text
fullscreen   → No browser UI at all. Entire screen.
standalone   → Looks like a native app. No URL bar.
minimal-ui   → Small navigation controls visible.
browser      → Standard browser tab. Does not qualify for Chrome install promotion.
```

You can query the current display mode in CSS:

```css
@media (display-mode: standalone) {
  /* Styles applied only when running as installed PWA */
  .install-banner { display: none; }
}
```

---

## Installability Criteria

Chrome distinguishes [install promotion](https://web.dev/articles/install-criteria) from the manual install options in its browser menu.

1. Serve the app over **HTTPS** in production.
2. Include a manifest with `name` or `short_name`, `start_url`, 192×192 and 512×512 icons, and a qualifying `display` mode such as `standalone`, `fullscreen`, `minimal-ui` or `window-controls-overlay`. Leave `prefer_related_applications` absent or set it to `false`.
3. Chrome's promotion criteria also account for an existing installation, whether the user has clicked or tapped, and whether they have viewed the page for at least 30 seconds.

Use a service worker to implement offline behaviour. Check your [target browsers’ install flows](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable) on real devices.

### Controlling the Install Prompt

Supporting browsers may fire `beforeinstallprompt` when the app qualifies. Start with the custom button hidden and expose it only after the event. Provide browser-menu instructions where a custom prompt is unavailable:

```javascript
let deferredPrompt;

window.addEventListener('beforeinstallprompt', (e) => {
  // Prevent the default mini-infobar
  e.preventDefault();
  deferredPrompt = e;

  // Show your custom install button
  document.getElementById('install-btn').style.display = 'block';
});

document.getElementById('install-btn').addEventListener('click', async () => {
  if (!deferredPrompt) return;

  const prompt = deferredPrompt;
  deferredPrompt = null;
  document.getElementById('install-btn').style.display = 'none';
  const { outcome } = await prompt.prompt();
  console.log(`User ${outcome === 'accepted' ? 'accepted' : 'dismissed'} install`);
});
```

Detecting whether the app is already installed:

```javascript
window.addEventListener('appinstalled', () => {
  console.log('PWA installed successfully');
  // Hide the install button, log analytics event
  document.getElementById('install-btn').style.display = 'none';
});
```

---

## App Shell Architecture

The app shell model separates the **minimal UI skeleton** (HTML, CSS, core JavaScript) from the **dynamic content**. The shell is cached aggressively on first visit so subsequent loads are instant — even offline.

```text
┌──────────────────────────────────────┐
│           App Shell (cached)         │
│  ┌──────────────────────────────┐    │
│  │   Header / Navigation        │    │
│  ├──────────────────────────────┤    │
│  │                              │    │
│  │   Content Area               │    │ ← Loaded dynamically
│  │   (fetched from network      │    │   from API / cache
│  │    or cache at runtime)      │    │
│  │                              │    │
│  ├──────────────────────────────┤    │
│  │   Footer / Tab Bar           │    │
│  └──────────────────────────────┘    │
└──────────────────────────────────────┘
```

### Implementing an App Shell

In your service worker install event, pre-cache the shell resources:

```javascript
const SHELL_CACHE = 'app-shell-v1';
const SHELL_FILES = [
  '/',
  '/index.html',
  '/styles/app.css',
  '/scripts/app.js',
  '/icons/icon-192.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE).then((cache) => cache.addAll(SHELL_FILES))
  );
});
```

Then serve the shell from cache in the fetch handler:

```javascript
self.addEventListener('fetch', (event) => {
  if (event.request.mode === 'navigate') {
    event.respondWith(
      caches.match('/index.html').then((response) => response || fetch(event.request))
    );
    return;
  }

  event.respondWith(
    caches.match(event.request).then((response) => response || fetch(event.request))
  );
});
```

---

## Browser Install and Offline Checks

Open Chrome DevTools → **Application** → **Manifest** to check manifest fields, icon previews, and reported installability issues. Install the app using the browser's install affordance, then launch it and verify its start URL and display mode. Switch offline and reload a previously visited route to verify the intended service-worker fallback. Repeat on the devices and browsers your app supports.

[Lighthouse 12 removed its PWA category](https://github.com/GoogleChrome/lighthouse/releases/tag/v12.0.0). Use Lighthouse for performance, accessibility, and other supported audits.

### Maskable Icons

Android adaptive icons require a "safe zone" — the inner 80% of the image. Add a maskable icon to your manifest:

```json
{
  "src": "/icons/icon-maskable-512.png",
  "sizes": "512x512",
  "type": "image/png",
  "purpose": "maskable"
}
```

Use [maskable.app](https://maskable.app) to preview how your icon looks in different shapes.

---

## PWA vs Native vs Hybrid

| Dimension | PWA | Native | Hybrid (Capacitor/Cordova) |
|-----------|-----|--------|---------------------------|
| Distribution | URL, no app store required | App Store / Play Store | App Store / Play Store |
| Installation | Browser prompt, instant | Download + install | Download + install |
| Update mechanism | Service worker, instant | Store review + user update | Store review + user update |
| Offline support | Service worker + Cache API | Full device API access | Plugin-dependent |
| Hardware access | Limited (camera, geolocation, sensors) | Full (Bluetooth, NFC, file system) | Plugin-dependent |
| Performance | Near-native with good patterns | Best possible | Worse than native |
| Development cost | Single codebase (web) | Per-platform codebase | Single codebase + plugins |
| Discoverability | Search engines + URL sharing | App store search | App store search |
| Push notifications | Supported (not on iOS Safari before 16.4) | Full support | Full support |
| Storage quota | Browser-managed, can be evicted | Unlimited | Plugin-dependent |

### When to Choose a PWA

- Your audience is primarily on the web and you want zero-friction access.
- You need fast iteration cycles without app store review delays.
- Your functionality can be achieved with available web APIs.
- You want a single codebase serving desktop and mobile.

### When Native Is Still Necessary

- You need deep hardware integration (Bluetooth LE peripherals, ARKit/ARCore, NFC writes).
- Your app is performance-critical (3D games, real-time video processing).
- You require persistent background execution beyond what the web platform allows.
- Your business model depends on app store visibility and in-app purchases.

---

## Key Takeaways

- A PWA is defined by characteristics (reliable, fast, engaging), not by a specific framework or library — any web app can become progressive incrementally.
- Use HTTPS and a web app manifest for install promotion. Add a service worker when the app needs offline behaviour.
- The web app manifest controls how the installed app appears: its name, icon, splash screen, display mode, and theme colour.
- App shell architecture separates the cacheable UI skeleton from dynamic content, enabling instant loads on repeat visits and offline access.
- Test install, launch, and offline behaviour in the browsers you support. Use Lighthouse for performance and accessibility checks.
- PWAs trade some native capabilities for zero-friction distribution, instant updates, and a single codebase — the right choice depends on your audience and required device APIs.

# PWA checks

Run these in addition to the normal audit when the target is a progressive web app: it has a web app manifest or a service worker, or the user calls it a PWA or an installable app. A PWA is used like an app, often from a phone's home screen with no browser controls, so check it that way.

Detect with read-only page script or the DOM: a `<link rel="manifest">` element and any service worker registration for the site. Record what was found.

## Safety

- Simulate offline and slow connections only through the browser tool's network emulation. Never turn off the user's real network.
- Do not unregister a service worker, clear caches or storage, or sign out in the user's session without approval.
- Do not accept a notification, location, camera, or install prompt unless the user approved that exact step. Observe when the prompt appears and what the page says around it.
- Do not submit real actions while offline to see whether they sync later. That is a mutation and needs approval.

## What to check

Report each group as ledger rows. At Quick depth, run only the first check of each group, within the normal budget. Focused and Deep Audit run all of them.

### Manifest and install

- The manifest loads and has a name, a short name, icons at 192 and 512 pixels, a start URL, a display mode, and theme and background colors.
- The start URL opens a useful screen for a signed-in user and a sensible one for a signed-out user.
- Any in-page install prompt appears after the user has seen value, explains the benefit, can be dismissed, and does not return on every visit.

### Standalone navigation

In an installed app there is no address bar, back button, or reload button. Use standalone display emulation when the tool supports it. Otherwise judge each screen by asking whether the page alone provides the control.

- Every screen has a visible way back or home. No screen is a dead end, including error, empty, and "not found" screens.
- A stuck or failed screen offers a retry inside the page.
- External links and sign-in redirects leave and return without stranding the user.
- Opening a deep link lands on the right screen, with a way to reach the rest of the app.

### Offline and poor connection

- With the network emulated offline, the app opens to something useful, or to a clear offline message, never a blank screen or the browser's error page.
- Content already viewed is still readable when the app is designed for that.
- Trying an action offline gives a plain message that says whether the action was saved for later or lost.
- On a slow connection, loading states appear and controls do not accept double submissions.
- Coming back online is noticed without a manual reload.
- For an approved offline save, observe the feedback offline, then reconnect and reopen the same record to check the stored value. Record each outcome separately. A tab that was open before disconnection does not demonstrate offline launch.

### Updates and stale content

- Compare a first load with a repeat visit. Note whether the repeat visit shows older content or an older version of the app.
- If the app announces a new version, the message is clear and the update does not discard work in progress.
- Record the service worker and cache state you observed, as a limit on how fresh the audited build was.

### Session and sign-out

- When a session expires inside the app, the user gets a clear path to sign in again and returns to where they were.
- Check sign-out only with approval. After it, cached private screens are no longer shown, including when offline.

### Permission prompts

- Notification, location, camera, and similar prompts appear in response to a user action, with the reason stated first, not on first load.
- After a "block" answer, the feature explains how to turn it on later and the rest of the app still works.

### Phone behavior

At the mobile viewport:

- The on-screen keyboard does not cover the field being typed in or the submit control. Viewport emulation cannot prove this, so judge fixed-position bars and add it to the manual checklist.
- Content keeps clear of the notch and the home indicator area.
- Pull to refresh, swipe gestures, and overscroll do not trigger accidental reloads or lose entered data.
- Both orientations are usable, or the locked orientation is deliberate.
- Returning to the app after it was in the background restores the same screen and entered values.

## Be honest about limits

Most browser tools cannot truly install a PWA, receive a push notification, or reproduce iPhone and Android differences. Mark those checks `NOT RUN`, never `PASS`. End the PWA section of the report with a short manual checklist the user can run on a real phone: install from the browser, open from the home screen, go offline in airplane mode, type in a form with the keyboard open, receive a notification, and reopen the app the next day.

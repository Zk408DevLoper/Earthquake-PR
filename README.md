# Earthquake Monitor

A mobile-friendly earthquake map and timeline powered by the EMSC / SeismicPortal catalogue. The Android application displays this website in a WebView and adds background monitoring, city/province lookup, and phone-dialer support.

## Run the website

Serve the repository with any static web server, for example `python -m http.server 8000`, then open `http://localhost:8000`. Location access requires HTTPS or localhost and permission from the user. Leaflet, map tiles, and catalogue requests require an internet connection. GitHub Pages hosts the deployed website.

## Where to make changes

| File | Purpose |
| --- | --- |
| `index.html` | Page sections, navigation, forms, and accessible labels |
| `style.css` | Theme variables, shared controls, responsive layout, and component styles |
| `script.js` | API requests, country filtering, map markers, timeline, report details, location, and contacts |

The Android source is maintained separately from this website repository. Its `MainActivity.java` hosts the WebView; `EarthquakeService.java` handles monitoring; `EMSCClient.java` requests catalogue data. Website changes do not require rebuilding Android unless the bridge changes.

## Reading the JavaScript

Settings and shared state are at the top. Named sections group theme handling, requests, country lookup, geometry filtering, map rendering, timeline/details navigation, estimated shaking, location details, frequency, contacts, and startup. `eventFromFeature()` normalizes catalogue records; missing numeric values remain `null`.

Timeline buttons call `selectEarthquake(eventId)` to render the details page. It saves a report snapshot so background refreshes do not erase the report being read. `showSelectedEarthquakeOnMap()` runs only when the user chooses **View on map**. **Back to timeline** restores focus to the report when it remains in the feed.

## Data and calculations

- GitHub Pages serves the dashboard. The browser queries the EMSC SeismicPortal catalogue directly when the dashboard opens, every five minutes while visible, and when returning to the foreground. It retains the last successful EMSC results with their fetch time if a later request fails.
- The timeline shows up to 300 reports from the past seven days in and around the Philippines. Nearby frequency uses a separate paginated query. It sends an approximate position to EMSC and filters the results to 100 km on the device.
- The website shows experimental PEIS estimates using the method based on [Grutas et al. (2026)](https://doi.org/10.3390/geohazards7020041). The calculation uses EMSC magnitude and reported depth, with hypocentral distance as an approximation for rupture distance. The website leaves the estimate unavailable if required inputs are missing.
- Catalogue data are provided by [EMSC SeismicPortal](https://www.seismicportal.eu/fdsn-wsevent.html) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Country lookup uses [OpenStreetMap Nominatim](https://operations.osmfoundation.org/policies/nominatim/).

## Android bridge

The website checks for each method so it can also run in a normal browser:

| JavaScript method | Android behavior |
| --- | --- |
| `AndroidBridge.setSystemBarColor(hex)` | Match system bars to the chosen theme |
| `AndroidBridge.goHomeAndTest()` | Start a notification test |
| `AndroidBridge.resolveCityProvince(latitude, longitude)` | Resolve a place label off the UI thread |

Android returns the place label through `window.receiveCityProvince(latitude, longitude, address)`. Results are ignored after the user has moved away. Keep method names synchronized in both projects. Do not return street addresses to this popup. `tel:` links open the dialer; they never place calls automatically.

## Privacy and contribution notes

Emergency contacts and theme preferences stay in browser/WebView local storage. Contact numbers are not sent to the earthquake API. Device coordinates are sent to services needed for location-based requests. Country lookup results are cached locally. Do not add API keys or private user data to this repository.

Use `textContent` for API values and contact names. When HTML templates are necessary, escape external strings with `escapeHtml()`. Keep editable contact fields selectable even though display text is not selectable. Text-copy restrictions are a presentation preference, not security.

Before submitting a change, run `node --check script.js`, then check the map, timeline → details → map flow, missing location permission, empty/error API responses, and contact add/remove/dial actions. Check narrow mobile widths and keyboard focus. Android builds must be checked separately in Android Studio.

## License

No project license has been selected yet. Public source visibility alone does not grant an open-source license. The maintainers should choose a license before inviting reuse. Third-party libraries, map attribution, and EMSC data terms apply independently.



## Historical threshold test

Open **Historical record replay** to search EMSC by UTC date or load the 2022 Luzon earthquake example. The preview uses the current experimental PEIS calculation and the inclusive PEIS II threshold. It checks the expected notification decision for the selected test location. Android notification delivery is tested on the separately maintained app.

## Android permissions and data handling

The app's source manifest declares the following permissions. Review the **merged release manifest** in Android Studio before release: dependency libraries may add declarations, and this source review is not a certification of Play policy or legal compliance.

| Permission | Purpose | Request / behavior |
| --- | --- | --- |
| `INTERNET` | HTTPS website, EMSC reports, map tiles, country/place lookup | Install-time normal permission; no runtime dialog |
| `ACCESS_COARSE_LOCATION` | Approximate position for nearby events and intensity estimates | Runtime, after explanation; supported without fine access |
| `ACCESS_FINE_LOCATION` | More precise position for distance calculations and city/province lookup | Runtime with coarse permission; user can choose approximate access |
| `POST_NOTIFICATIONS` | Earthquake alerts and monitoring status | Runtime on Android 13+, after explanation; denial must not block website use |
| `FOREGROUND_SERVICE` | Ongoing user-visible monitoring service | Normal manifest permission; persistent monitoring status subject to OS settings |
| `FOREGROUND_SERVICE_LOCATION` | Declare the location foreground-service type on supported Android versions | Manifest capability; requires location access and eligible foreground-service startup |

The source manifest does not request `ACCESS_BACKGROUND_LOCATION`, `READ_CONTACTS`, `CALL_PHONE`, camera, microphone, or SMS access. Entering a contact does not read the system address book. `ACTION_DIAL` opens the dialer and leaves the call decision to the user.

### Permission flow

Before requesting location, the Android host explains nearby reports, intensity estimates, continued foreground-service location use after the screen closes, external requests, and Settings controls. **Not now** continues without location and suppresses another request during that activity session. A new app launch can offer access again; Android controls whether another system prompt is allowed. Runtime denial resolves any pending WebView location callback as denied. Approximate-only location is accepted. Website location grants are restricted to the HTTPS GitHub Pages host.

Notification access has its own explanation and **Not now** action. Notifications are optional and denied access must not block the website. Monitoring is started while the activity is visible after location permission is granted. This does not grant unrestricted background startup or guarantee monitoring survives OS termination. Users can revoke permissions through **Settings → Apps → Earthquake Monitor → Permissions**, adjust notifications separately, and stop monitoring through Android's active-app controls or force-stop.

### Data and storage

Coordinates are used in EMSC earthquake requests and OpenStreetMap Nominatim country queries. Android's geocoding provider receives coordinates to resolve city/province. Map providers receive tile requests indicating the viewed region. Contact names/numbers and preferences are stored in the website's local storage; contact numbers are not sent to EMSC or an app-owned contacts server. The manifest currently enables Android backup, so local app data may be included according to OS and backup rules. Clearing app storage removes local contacts/preferences. Check provider policies and retention separately before publishing a privacy policy.

### Release verification still required

Test on real devices: approximate-only permission, precise permission, denial, repeated denial, revocation while monitoring, notifications denied, and stopping the foreground service. Inspect the merged release manifest and Android location/foreground-service behavior for the actual target SDK. Verify that disclosure matches third-party services, the release's backup rules, and any analytics added later. Prepare the applicable store privacy policy, Data safety form and foreground-service declarations before distribution. These documentation changes do not establish automatic compliance with every platform or research protocol.

Android references: [runtime permissions](https://developer.android.com/training/permissions/requesting), [location permissions](https://developer.android.com/develop/sensors-and-location/location/permissions), [foreground-service types](https://developer.android.com/develop/background-work/services/fgs/service-types), [notification permission](https://developer.android.com/develop/ui/views/notifications/notification-permission).



## Android SQLite archive

The Android monitoring service now saves live EMSC reports to app-private `earthquake_research.db`, table `earthquake_reports`, using Android's built-in SQLiteOpenHelper. No additional storage permission or dependency is needed. The helper is `EarthquakeDatabase.java` in the separate Android project.

Each event ID has one latest row: original report JSON, origin time/region/magnitude/epicenter, nullable reported depth, effective model depth, fallback flag, distance, estimated intensity/category, model version and first/last save timestamps. Repeated polling updates the row while preserving its first-save time. At most 2,000 events are retained; oldest last-saved rows are pruned. This is a bounded latest-report archive, not an immutable longitudinal dataset or measured-intensity validation set. Notification tests are excluded. Existing notification deduplication stays in SharedPreferences.

Writes run on the monitoring worker, with bound values and transactions. Database errors are logged without intentionally stopping alert delivery. No exact user GPS coordinates or contact numbers are stored in this archive, although distance/intensity remain location-derived data. The database is local, not uploaded by this feature, and may be included in Android backup under existing app backup settings. Clearing app storage removes it.

Rebuild/install Android, allow location, and let monitoring successfully retrieve reports. In Android Studio open App Inspection → Database Inspector → earthquake_research.db → earthquake_reports. For example: `SELECT event_id, reported_depth_km, model_depth_km, estimated_intensity, shaking_category FROM earthquake_reports ORDER BY last_saved_at DESC LIMIT 50;`

The helper exposes `readRecentReports(limit)` for future native archive/export screens. The website timeline still uses live EMSC requests; this change does not add an archive screen or offline website timeline. SQLite schema checks passed in desktop SQLite; Android compilation and device persistence tests remain required.



## Country emergency contacts

Emergency services presets are separate from editable personal contacts. Each row has an explicit Call link, opening the dialer through the existing ACTION_DIAL handler; no CALL_PHONE or READ_CONTACTS permission is added. Presets are selected from the country lookup result, with a manual in-session override for travel, border areas and denied/unavailable location. The UI displays the country and asks users to confirm it. Unknown countries receive no guessed fallback number. Do not assume 112 or 911 works everywhere.

Initial coverage: Philippines, Taiwan, India, United States, United Kingdom, Australia, New Zealand, and the 27 EU member states. Sources are attached to each country entry in EMERGENCY_DIRECTORY and linked from the UI. Verified 2026-11-09 against the Philippines eGov hotline directory, Taiwan National Fire Agency, India ERSS, US National 911 Program, UK government, Australia Triple Zero, New Zealand Police, and European Commission 112 directory. Recheck sources before adding or changing numbers. Emergency numbers remain strings to preserve leading zeros such as Australia's 000.

This feature needs no additional location queries. It refreshes presets after the existing country lookup or cache assignment and never persists country services into the user's personal contact list. Cached country detection can be stale, so the explicit manual country selector remains available. Call-button tests inspect tel links without placing calls.


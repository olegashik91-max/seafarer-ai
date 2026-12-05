# seafarer-ai
Международная платформа помощи морякам

## Отложено до заключительного этапа

- Gmail API: создать проект Google Cloud (Seafarer AI), включить Gmail API, настроить OAuth и тестовых пользователей, зарегистрировать OAuth Client ID для сайта, подготовить черновики с адресом работодателя, темой, сопроводительным письмом и выбранными PDF (RU, EN или оба). Пользователь проверяет и отправляет письмо самостоятельно. Перед публичным запуском проверить требования Google к верификации и защите данных.
- Автоматизация статусов откликов после подключения Gmail: с отдельного согласия пользователя и минимально необходимыми разрешениями отслеживать ответы по связанным с откликами перепискам, анализировать содержание, предлагать статус (на рассмотрении, приглашение, отказ, трудоустройство) и уведомлять моряка. Не менять неоднозначные статусы без подтверждения. Сохранить ручное управление и возможность отключить доступ к почте. Перед реализацией проверить требования Google к обработке данных и разрешениям.
- Будущее Android-приложение: проверить передачу получателя, текста и вложений в установленные почтовые клиенты; сохранить ручной резервный способ.
- Тарифы и платные функции отложены.
- Web Push: на заключительном этапе подключить Firebase Cloud Messaging (по возможности в общем проекте Google Cloud), серверную проверку событий и расписаний, безопасное хранение подписок и настроек, разрешение и отключение уведомлений пользователем. Уведомления о документах, откликах, ответах работодателей, подходящих вакансиях и готовности к контракту; проверить доставку на Android, iOS и компьютерах. До подключения сохранить экспорт в календарь (.ics).
- Firebase Authentication: подготовленный раздел аккаунта активировать после создания проекта Google Cloud/Firebase. Зарегистрировать Web App, включить Email/Password и Google, добавить olegashik91-max.github.io в Authorized domains, настроить серверную политику паролей, проверку email и защиту от перечисления адресов. В index.html установить только публичную конфигурацию accountFirebaseConfig, не секреты. Проверить регистрацию, вход, восстановление и выход на телефоне. До облачной синхронизации локальные данные не изолированы аккаунтом; интерфейс предупреждает об этом.
- Cloud Firestore: before enabling `cloudEnabled` in index.html, deploy and test `firebase/firestore.rules` (verified email + matching account UID, deny by default), select storage region and privacy policy, test cross-account denial, backup/restore/delete and concurrent writes. Initial manual backup is limited to 450 KB and contains saved CVs/portraits, document names/dates, vacancy history, reminders and English progress; excludes document scans and unsaved CV edits. Confirm ownership and replacement before upload/restore. Restored local data persists after logout: do not use shared devices. Automatic synchronization, full account data isolation on local device, account deletion and larger attachments remain future work.


## Exam bank roadmap (10,000 questions)

The target is 10,000 unique bilingual practice items, **not** 10,000 currently available or official exam questions. The initial catalog consists of 56 built-in items plus 8 modular COLREG definitions. The manifest `exam-bank/manifest.json` records the target allocation across officers, deck ratings, engineers, motormen, ETOs, service, fleets, English, conventions and safety. It does not assert that those targets have been reached.

Add UTF-8 JSON packs (up to 500 questions each) under `exam-bank/`, register each file, topic and actual count in the manifest, and keep permanent unique IDs. Each question has RU/EN stems and aligned answer options, zero-based correct answer index, explicit roles and difficulty 1–4, bilingual explanation, source URL, source section, checked date and practice status. Preserve existing IDs for review history. Only publish questions whose facts, translations, answer options and sources have been checked by a competent reviewer. Structural checks cannot establish factual correctness. Do not replicate restricted commercial exam banks; negotiate authorization separately for Delta, CES, Marlins and other protected materials. The catalog must not imply certification or official examination status. The current supported diagrams are limited to the four built-in signal types; richer media and formal expert review are future work.

Run `node scripts/validate_exam_bank.mjs` before publishing; Pages also validates and copies the catalog. The browser lazily loads relevant packs and falls back to built-in questions on a load error. A question-count selection is a maximum, never a guarantee of that many matching questions. Statistics and errors are stored locally only when enabled; weak-topic selection prioritizes prior mistakes and lower observed accuracy. Browser testing and deployment verification remain necessary.


## Mandatory employment applicability and question quality gate (2026-12-05)

The 218 prior catalog questions (including 56 legacy items) are retained as drafts until item-by-item content audit; previous source dates and structural validation alone do not establish content accuracy. The initial 8 employment items are AI-source-checked, not independently expert-reviewed. Default practice excludes drafts; optional draft practice is available only when neither flag nor fleet is selected. Reviewed records must have a validated `review` object with state, date, review method and explicit flag/fleet scope. International questions are not assumed applicable to every fleet. Flag-specific questions are never shown under another flag. The initial six flag references are UK, Germany, Malta, Marshall Islands, Liberia and Panama, with merchant-fleet scope only. Unsupported flags must not imply eligibility. Do not infer flag from company location.

Before marking each existing or new question source-checked: verify the correct answer and each distractor, RU/EN equivalence, current primary source and section, scope (flag, ship type, role and applicable exceptions), check date, and preserve ID; correct or quarantine errors. Re-audit changes in conventions, national legislation and company criteria. Obtain independent expert approval before presenting a bank as professionally verified or official. Country of citizenship, issuing administration, certificate type/validity/recognition, visas, nationality restrictions, employer-specific criteria and safe manning must be checked separately from study results; no automatic eligibility claim. Future profile expansion should include structured issuing-country, certificate and employer rules with source, effective date and explicit unknown state. No exact counts of recognized certificates without current authority evidence.


## Superseding exam policy: no flag selector (2026-12-05)

Do not require the user to choose a vessel flag. Filter by rank, fleet, topic and difficulty. The training pool is restricted to source-checked records; drafts remain in reserve and are never offered as practice. National items require explicit jurisdiction in both question languages and a validated bilingual `context` note, with supporting links where needed. Where official requirements differ, specify the affected rank, vessel type, situation, administration, exceptions and source for each rule. Never conflate local navigation rules with flag-state requirements. Compare substantive differences only with verified evidence, not administrative terminology alone. Keep independent expert-review status distinct. The previous flag-selection/draft mode is superseded. A source check is not proof of eligibility or qualification. Audit the remaining catalog item by item before activating it.


## Vacancy comparison (2026-12-05)

New feature: save vacancies in favorites, then select 2–3 in My workspace to compare rank, company, fleet, vessel, flag if supplied, joining date, pay as advertised, duration and missing details. Uses exact saved job keys and current feed if matched, otherwise a bounded snapshot stored only with the existing workspace persistence settings. Legacy saves without metadata show unknown values. No salary conversion, invented terms, automatic job choice or employment-eligibility assertion. Source links and collection dates remain visible. Selection is session-only. The exam-bank expansion is paused at 227 catalog records (17 AI-source-checked, 210 reserved), pending later audit and expert review. Deferred integrations remain deferred.


## Contract preparation checklist removed

The separate contract preparation checklist was removed at the user's request. Existing document expiry monitoring, reminders, vacancy comparison and contract review remain available. Any previously stored checklist record is no longer read or written; other local data is unchanged. Exam question expansion and deferred integrations remain paused.


## Personal maritime calendar

Monthly Monday-first calendar in My workspace, with six color-coded categories, inclusive date ranges, editing and deletion of up to 200 manual events, optional lead reminders and a day agenda. Automatically displays dated documents, CV availability (not confirmed joining), and active existing reminders. Optional local storage is separate from other workspace data; not included in deferred cloud backup. Calendar .ics export includes current/future events and VALARM entries; import into device calendar and verify alarms. No background push or automatic sync. Existing reminder UIDs retained for export compatibility. No exam bank changes. Browser and deployment verification remain necessary.


## Offline mode

Service worker caches only an explicit versioned list of public same-origin assets: HTML, modular exam manifest and packs, PDF generator and fonts. Build script hashes the exact deployed content, and the workflow validates the generated worker. Install succeeds only when all required assets have been cached. New versions wait until old controlled tabs close; no forced reload while working. Live vacancy feed, remote AI, external links, speech recognition, OCR and PDF reading are not guaranteed offline. Network failure hides live vacancies instead of serving cached listings; saved favorites remain local. Personal data is never stored in the service-worker cache; existing opt-in browser storage applies. No background sync, push or account activation. Offline browser/device acceptance testing remains required (load connected, wait for ready, reload in airplane mode, verify data and PDF, restore connection and test feed). Exam expansion still paused.


## Website completion before native apps

Native Android/iOS development is deferred until the web version is finished. The home screen groups all 13 existing sections into Employment, My workspace, Learning, and Support and tools; no section is removed. A Playwright Chromium smoke test is required before deployment, covering mobile-size navigation, RU/EN, font and theme controls, calendar persistence and offline reload, and vacancy suppression offline. This is a smoke test, not comprehensive device, accessibility, security or functional acceptance testing. Account/cloud, mail attachments, push, monetization and exam expansion remain deferred as previously documented.


## User preferences and local data controls

Language, normal/large text and light/dark theme are persisted locally; existing header controls and workspace selectors stay synchronized. A versioned local JSON backup contains only saved CVs (including stored portraits), document metadata, saved jobs, reminders, English progress, calendar events, exam statistics and preferences; no credentials, unsaved edits, scanned documents or email drafts. Explicit confirmation for download and replacement; 8 MB file limit, schema validation and allowlisted record reconstruction. Restore replaces the saved records and reloads, with best-effort rollback on storage failure. Two confirmations for local personal data deletion, retaining appearance preferences and unrelated browser storage. This is not cloud sync or encrypted storage. Browser testing still required. Exam bank and native app development remain paused.


Backup acceptance testing now includes actual JSON download, valid replacement and reload, and confirmed deletion in a synthetic browser profile, while preserving preferences and unrelated local storage. Close other tabs before replacement or deletion. The build runner is pinned to Ubuntu 24.04 for Playwright compatibility. Publication requires passing browser tests; real-device and account integration checks remain outstanding.


### Paused by project owner — 2026-12-05
Further exam question authoring and catalog expansion are deferred until explicitly resumed. Preserve the existing question bank and the 10,000-question long-term target. Continue other platform development; do not start additional question batches automatically.


## Account activation gate

See `firebase/ACCOUNT_SETUP.md`. Public Firebase Web App config and owner-approved Authentication settings are required. Registration stays inactive; CSP changes must be restricted to actual project endpoints and tested before activation. Account controls now report offline state and explain session-only login and non-isolated local records. Firestore remains disabled.

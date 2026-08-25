# ForeverPhysics One-Month Execution Plan

Start: **Wednesday 26 August 2026**

Finish: **Friday 25 September 2026**
Target outcome: **ForeverPhysics live with parent-funded subscriptions, all agreed UK domestic A-Level Physics specifications, and 100 partner invitations sent.**

Reaching 1,000 paid subscribers is the commercial target, not a result that a checklist can guarantee by 25 September.

## Robot rules

- At 19:00, open this file and perform the first unchecked task.
- Complete no more than one checkbox per calendar day.
- Do not skip a day during this 31-day sprint.
- Give the task up to 45 minutes of your attention. Codex may continue working after that.
- Do not begin the next checkbox until the current task meets its stated definition of done.
- If an external account is being verified, record `WAITING` beside the task after submitting everything requested, mark it complete, and continue.
- For every technical task, paste its entire dated task into Codex followed by the Master Execution Prompt below.
- If anything fails, paste the error into Codex with: **“Diagnose this, implement the safest fix, test it, and tell me exactly what remains.”**
- Do not redesign, rename, compare vendors, add another qualification, or change the prices.
- One subscription unlocks every released board for **£5/month or £50/year**.
- The payer and learning beneficiary remain separate.
- Never release a board whose automated completeness report fails.
- Existing OCR students and progress must remain compatible.
- “All boards” means OCR A H556, AQA 7408, Pearson Edexcel 9PH0, OCR B H557, Eduqas, WJEC, and CCEA 1210.
- GCSE, International A-Level, IB, Scottish qualifications and other subjects are outside this sprint.

## Master Execution Prompt

Paste this after every technical dated task:

```text
Implement this task completely in the current ForeverPhysics repository.

Inspect existing code and tests before editing. Make the safest in-scope assumptions
without asking me to choose between implementation options. Preserve existing data,
routes, visual identity and compatibility. Do not modify or delete the committed
local SQLite database. Use official specification sources only.

Run focused tests, Django system checks and migration consistency checks. Repair
failures caused by this task. Do not hide failures or silently fall back when AI
generation fails. Review the diff for secrets, unrelated files, generated artifacts
and legacy branding.

Create one reviewable git commit for this dated task only. Finish by reporting:
1. outcome,
2. tests run and results,
3. commit hash,
4. the single next manual action, if one is genuinely required.
Do the implementation now; do not stop after proposing a plan.
```

## Fixed commercial configuration

- Product: `ForeverPhysics Complete A-Level Physics`
- Monthly price: `£5.00`
- Annual price: `£50.00`
- Support sender: `ForeverPhysics <support@foreverphysics.com>`
- Stripe statement descriptor: `FOREVERPHYS`
- Rewardful campaign: `ForeverPhysics Partners`
- Partner commission: `20% of the first 12 payments`
- Referral cookie: `60 days`
- Hosting: Render web service plus managed PostgreSQL in Frankfurt
- Transactional email: Resend
- Public domain: <https://foreverphysics.com>

## Official specification sources

- AQA 7408: <https://www.aqa.org.uk/subjects/physics/a-level/physics-7408>
- Pearson Edexcel 9PH0: <https://qualifications.pearson.com/en/qualifications/edexcel-a-levels/physics-2015.html>
- OCR B H557: <https://www.ocr.org.uk/Images/171729-specification-accredited-a-level-gce-physics-b-advancing-physics-h557.pdf>
- Eduqas: <https://www.eduqas.co.uk/qualifications/physics-asa-level/>
- WJEC: <https://www.wjec.co.uk/qualifications/physics-asa-level/>
- CCEA 1210: <https://ccea.org.uk/downloads/docs/Specifications/GCE/GCE%20Physics%20%282016%29/GCE%20Physics%20%282016%29-specification-Standard.pdf>

## Board Build Prompt

Use this exact prompt on every board build day, replacing the two printed placeholders mechanically:

```text
Build the complete {{BOARD}} curriculum from {{SOURCE}}.

Record specification title, code, version, effective dates, source URL and source
checksum. Do not use revision websites or commit copyrighted source PDFs unless
redistribution is explicitly permitted.

Safely extract every assessable section. Separate core content, mathematics,
practicals, optional pathways and assessment restrictions. Paraphrase
student-facing objectives while retaining internal source references.

Map each objective to a canonical physics concept without assuming similarly named
objectives are equivalent. Record board-specific scope, terminology, formulae and
assessment differences.

Create an idempotent dry-runnable importer. Repeated runs must update rather than
duplicate. Progress must remain isolated by specification.

Generate or adapt validated question coverage for every objective using existing
alignment, distractor and structured-response checks. Never expose a question from
another board without an explicit validated mapping. Generation failures must
remain actionable job errors.

Produce a machine-readable completeness report. Do not expose this board publicly
today. Run tests and commit the build.
```

## Board Release Prompt

Use this exact prompt on every board release day, replacing the printed placeholder mechanically:

```text
Validate and release {{BOARD}}.

The release gate must fail unless every assessable section is mapped, every core
objective has usable question coverage, optional routes remain separate, practical
and mathematical skills are represented, cross-board leakage is absent, and every
source reference resolves.

Expose the board in registration, account settings, course selection, practice,
progress, certificates and parent-payment requests. A subscription price must not
change. Switching boards must preserve old progress and create independent progress
for the new board.

Exercise teacher preview, paid student practice, public demo, monthly self-payment,
annual self-payment, parent-funded payment, board switching and switching back,
mobile practice, certificate progress and cancellation. Repair failures and add
regression tests.

Release and deploy only after all gates pass. Update landing and partner copy, then
commit the release.
```

## Outreach scripts

Use only publicly listed business contact details belonging to tutors, schools, revision providers and physics creators. Never contact students or a prospect marked `DECLINED`.

Initial message subject:

```text
A-Level Physics practice for your students + recurring commission
```

Initial message:

```text
Hi {{FIRST NAME}},

I built ForeverPhysics, an A-Level Physics practice system that tracks progress
against individual learning objectives across the major UK exam boards.

Here is the 60-second demonstration:
{{VIDEO URL}}

Students pay £5/month or £50/year. Parents can pay through a secure request.
You receive 20% of the first 12 payments through your tracked link. There is no
setup call.

If you would like a link, reply YES and I will create it.

Best,
Freddie
ForeverPhysics
https://foreverphysics.com

If this is not relevant, reply NO and I will not contact you again.
```

First follow-up, sent four days after the initial message:

```text
Hi {{FIRST NAME}},

Just checking this reached you. If ForeverPhysics is useful to your A-Level
Physics audience, reply YES and I will send your referral link. No call is needed.

Best,
Freddie
```

Final follow-up, sent ten days after the initial message:

```text
Hi {{FIRST NAME}},

This is my final note. If you would like a ForeverPhysics referral link, reply YES.
Otherwise I will close this here and will not contact you again.

Best,
Freddie
```

For every `YES`: create the Rewardful affiliate, send its link, and mark `ACTIVE`.

For every `NO`: mark `DECLINED` and never contact them again.

## Dated checklist

- [x] **2026-08-26 — Establish the sprint branch and baseline.** Open a terminal in the repository, run `git switch main`, `git pull --ff-only`, `git switch -c one-month-launch`, capture `git status`, run the existing deterministic test suite with external APIs mocked or disabled, and ask Codex to fix any unresolved merge markers or syntax errors without changing behaviour. Done when the branch exists, Django starts, baseline failures are documented, and the worktree contains no unexplained changes.

- [ ] **2026-08-27 — Prepare production hosting.** Give Codex this task plus the Master Execution Prompt: configure Render with a managed PostgreSQL database in Frankfurt, environment-based secrets, WhiteNoise/static assets, a health endpoint, safe migrations, and a documented SQLite-to-PostgreSQL data procedure; preserve the SQLite file untouched. Create or update the Render services and enter the reported environment variables. Done when the Render preview URL and health endpoint load.

- [ ] **2026-08-28 — Configure the complete commerce stack.** Activate Stripe live mode with product `ForeverPhysics Complete A-Level Physics`, £5 monthly and £50 annual recurring prices, support email and statement descriptor from this file; verify `foreverphysics.com` in Resend and send yourself a test; create Rewardful Starter campaign `ForeverPhysics Partners` with 20% for 12 payments and a 60-day cookie. Record all test/live price IDs and public integration IDs in a private password manager, never in Git. Done when all three services are configured or their required verification submissions are pending.

- [ ] **2026-08-29 — Implement payer, subscription and entitlement data.** Give Codex this task plus the Master Execution Prompt: Stripe is authoritative; model billing payer separately from learning beneficiary; support self-payment, parent payment, one payer eventually funding several students, exactly one active entitlement per student, monthly/annual prices, cancellation at period end and paid-through access; add clean migrations, admin, service-layer authorization and compatibility for existing enrolments. Done when migration, model and authorization tests pass.

- [ ] **2026-08-30 — Implement Stripe checkout and webhooks.** Give Codex this task plus the Master Execution Prompt: add monthly/annual hosted checkout, success/cancel pages and secure idempotent signed webhooks for creation, successful payment, updates, failures, refunds and cancellations; reordered/replayed events must not duplicate accounts, subscriptions or entitlements; use webhook truth rather than browser redirects. Done when forged-signature, replay, reordering and state-transition tests pass.

- [ ] **2026-08-31 — Implement the complete parent-payment journey.** Give Codex this task plus the Master Execution Prompt: add `Ask a parent or guardian to pay`; require permission confirmation; allow cancellation; limit to three requests per student per 24 hours; use random safely stored single-use seven-day tokens; email the parent the student's first name, masked email, £5/£50 choices and no-obligation wording; place the invitation ID in trusted checkout metadata; activate only the intended student after verified payment; never expose learning data. Done when expiry, tampering, enumeration, replay, rate-limit and privacy tests pass.

- [ ] **2026-09-01 — Implement transactional email and separate billing management.** Give Codex this task plus the Master Execution Prompt: integrate mocked/testable Resend templates for activation, existing-account access, parent request, payment failure, cancellation and login; add self-payer and parent-payer time-limited management links leading only to their Stripe portal; parents may manage invoices/payment/cancellation but cannot view learning data, and students cannot view parent billing. Done when delivery, ownership and information-disclosure tests pass.

- [ ] **2026-09-02 — Implement the paywall, demo and board selector.** Give Codex this task plus the Master Execution Prompt: keep exactly one logged-out demo; require active entitlement for paid learning except authorised teachers; offer OCR A, AQA, Edexcel, OCR B, Eduqas, WJEC, CCEA and `I am not sure`; unreleased boards display `Coming this month`; uncertain students can demo but not start specification progress; switching boards preserves isolated old progress; one subscription covers all. Done when the complete authorization matrix and mobile/desktop tests pass.

- [ ] **2026-09-03 — Implement production safeguards and public policies.** Give Codex this task plus the Master Execution Prompt: add actionable AI job errors with heuristic fallback disabled, generation/rate limits, privacy-safe logs, backup/restore instructions and a read-only subscription consistency command; publish draft Terms, Privacy, Cookies, Cancellation/Refund and Contact pages explaining under-18 use, parent/student separation, Stripe, OpenAI, retention, deletion, prices and recurring billing. Complete the ICO fee checker, save the result, and create monthly bookkeeping plus £75,000 VAT-review reminders. Done when checks/tests pass and every policy is linked from the footer.

- [ ] **2026-09-04 — Run the complete pre-production acceptance test.** In Stripe test mode create a self-paying student and a separately parent-funded student; test monthly, annual, activation emails, paid course access, portal ownership, cancellation, paid-through expiry, refund and webhook replay; then test teacher preview, subscribed practice and public demo at desktop/mobile widths, including five questions, navigation, calculator, help, feedback, progress, resources, flags, certificates, automatic advance, logout and return. Give every failure to Codex. Done only when all paths pass with no critical defect.

- [ ] **2026-09-05 — Launch the OCR product publicly.** Merge `one-month-launch` into `main` with a merge commit, push `main`, deploy Render, point `foreverphysics.com` to Render through Cloudflare while retaining the old tunnel configuration, verify HTTPS/health, make one real £5 purchase, activate, cancel and refund it, and confirm both Stripe and ForeverPhysics agree. Done when OCR A self-payment and parent-payment are live.

- [ ] **2026-09-06 — Build AQA 7408.** Paste the Board Build Prompt with `{{BOARD}} = AQA 7408` and its fixed official source, followed by the Master Execution Prompt. Done when the importer, question coverage, tests and completeness report exist without exposing AQA publicly.

- [ ] **2026-09-07 — Validate and release AQA 7408.** Paste the Board Release Prompt with `{{BOARD}} = AQA 7408`, followed by the Master Execution Prompt. Done only when every gate and all ten release paths pass and AQA is deployed.

- [ ] **2026-09-08 — Build Pearson Edexcel 9PH0.** Paste the Board Build Prompt with `{{BOARD}} = Pearson Edexcel 9PH0` and its fixed official source, followed by the Master Execution Prompt. Done when the importer, question coverage, tests and completeness report exist without exposing Edexcel publicly.

- [ ] **2026-09-09 — Validate and release Pearson Edexcel 9PH0.** Paste the Board Release Prompt with `{{BOARD}} = Pearson Edexcel 9PH0`, followed by the Master Execution Prompt. Done only when every gate and all ten release paths pass and Edexcel is deployed.

- [ ] **2026-09-10 — Build OCR B H557.** Paste the Board Build Prompt with `{{BOARD}} = OCR B H557` and its fixed official source, followed by the Master Execution Prompt. Done when the importer, question coverage, tests and completeness report exist without exposing OCR B publicly.

- [ ] **2026-09-11 — Validate and release OCR B H557.** Paste the Board Release Prompt with `{{BOARD}} = OCR B H557`, followed by the Master Execution Prompt. Done only when every gate and all ten release paths pass and OCR B is deployed.

- [ ] **2026-09-12 — Build Eduqas A-Level Physics.** Paste the Board Build Prompt with `{{BOARD}} = Eduqas A-Level Physics` and its fixed official source, followed by the Master Execution Prompt. Done when the importer, question coverage, tests and completeness report exist without exposing Eduqas publicly.

- [ ] **2026-09-13 — Validate and release Eduqas A-Level Physics.** Paste the Board Release Prompt with `{{BOARD}} = Eduqas A-Level Physics`, followed by the Master Execution Prompt. Done only when every gate and all ten release paths pass and Eduqas is deployed.

- [ ] **2026-09-14 — Build WJEC A-Level Physics.** Paste the Board Build Prompt with `{{BOARD}} = WJEC A-Level Physics` and its fixed official source, followed by the Master Execution Prompt. Done when the importer, question coverage, tests and completeness report exist without exposing WJEC publicly.

- [ ] **2026-09-15 — Validate and release WJEC A-Level Physics.** Paste the Board Release Prompt with `{{BOARD}} = WJEC A-Level Physics`, followed by the Master Execution Prompt. Done only when every gate and all ten release paths pass and WJEC is deployed.

- [ ] **2026-09-16 — Build CCEA GCE Physics 1210.** Paste the Board Build Prompt with `{{BOARD}} = CCEA GCE Physics 1210` and its fixed official source, followed by the Master Execution Prompt. Done when the importer, question coverage, tests and completeness report exist without exposing CCEA publicly.

- [ ] **2026-09-17 — Validate and release CCEA GCE Physics 1210.** Paste the Board Release Prompt with `{{BOARD}} = CCEA GCE Physics 1210`, followed by the Master Execution Prompt. Done only when every gate and all ten release paths pass and CCEA is deployed.

- [ ] **2026-09-18 — Run the all-board regression and production audit.** Give Codex this task plus the Master Execution Prompt: test every board in teacher, self-paid student, parent-paid student and demo modes; verify board changes preserve isolated progress, options never leak, certificates name the correct specification, all completeness reports pass, production migrations are consistent, static assets load and live webhooks/email/jobs are healthy. Done when no additional failures or critical warnings remain.

- [ ] **2026-09-19 — Complete referral attribution and the partner page.** Give Codex this task plus the Master Execution Prompt: integrate Rewardful into monthly, annual, self-paid and parent-paid checkout without ever blocking payment; respect cookie consent; create responsive `/partners/` copy offering 20% of the first 12 payments, all released boards, no joining fee, no required call and no minimum audience. Make one attributed Stripe test purchase. Done when Rewardful shows the correct test partner and payment.

- [ ] **2026-09-20 — Produce the complete partner kit.** Record one unlisted YouTube video of no more than 60 seconds, without rerecording minor mistakes: `ForeverPhysics helps A-Level Physics students practise individual learning objectives for their exam board. Students receive guidance and see what still needs work. Every major UK board is included for five pounds per month or fifty pounds per year. Parents can pay through a secure request, and partners receive twenty percent of the first twelve payments.` Save the URL, outreach scripts and a screenshot of the board selector in a folder named `ForeverPhysics Partner Kit`. Done when the folder contains all three assets.

- [ ] **2026-09-21 — Build the 100-partner prospect list.** Ask Codex to research publicly listed business contacts using `A-Level physics tutor UK`, `AQA physics tutor`, `Edexcel physics tutor`, `OCR physics tutor`, `site:youtube.com A-Level Physics UK`, and equivalent Eduqas/WJEC/CCEA searches; require exactly 100 relevant tutors, schools, revision providers or physics creators, exclude students/private details/duplicates, and export Name, Organisation, Board, Website, Public business contact, Status=`FOUND` into the Partners sheet. Done when 100 valid rows exist.

- [ ] **2026-09-22 — Send partner invitations 1–25.** Process any existing replies first using the fixed YES/NO rules, then send the exact initial outreach message to rows 1–25, personalising only first name and inserting the real video URL; record date and status `CONTACTED`. Done when exactly 25 valid messages have been sent or every undeliverable address has been replaced and sent.

- [ ] **2026-09-23 — Send partner invitations 26–50.** Process all replies first, create links for every YES, then send the exact initial outreach message to rows 26–50, record date and `CONTACTED`, and replace every undeliverable prospect. Done when the second set of 25 valid messages has been sent.

- [ ] **2026-09-24 — Send partner invitations 51–75.** Process all replies first, create links for every YES, then send the exact initial outreach message to rows 51–75, record date and `CONTACTED`, and replace every undeliverable prospect. Done when the third set of 25 valid messages has been sent.

- [ ] **2026-09-25 — Send partner invitations 76–100 and close the sprint.** Process all replies first, create links for every YES, send every four-day follow-up now due, then send the exact initial outreach message to rows 76–100 and update every status; record active subscribers, MRR, cancellations, interested partners, active partners, all-board health and outstanding support in the Dashboard. Done when 100 initial invitations are sent, every due reply/follow-up is processed, all seven specifications remain live, and the first post-sprint action is written as `Continue daily partner outreach until Stripe shows 1,000 active subscribers`.

## If fear stops you

Paste this into Codex:

```text
I am completing the first unchecked task in tasks.md. Perform every repository
action you safely can. Break the remaining manual portion into individual clicks
or commands and show me only the next one. Do not discuss strategy, propose extra
features or ask me to choose between alternatives.
```

Perform the one action shown. That counts as restarting; continue the same checkbox tomorrow if necessary.

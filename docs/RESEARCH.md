# Engineering decisions and sources

ScopeKit consolidates earlier reusable navigation, backend and frontend kits. The working tree of any private application and the developer's live editor settings were outside this build. No private project file or business rule is needed. Existing local preferences, extensions, shortcuts and installed versions remain unknown. Use the [client smoke test](COMPATIBILITY.md#five-minute-client-acceptance-test) on your machine.

## Why the kit is shaped this way

| Decision | Evidence and trade-off |
| --- | --- |
| Short instruction guide, indexed workflows and separate references | The [Agent Skills specification](https://agentskills.io/specification), [writing guidance](https://agentskills.io/skill-creation/best-practices) and [context engineering discussion](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) motivate exposing details when needed. Explicit files also work in clients without native pickers. Context cost depends on the host |
| Static map plus focused lookups | [Aider's repository map](https://aider.chat/docs/repomap.html) illustrates selective code context. ScopeKit uses standard-library AST, Git paths and manifest hints to keep installation small. It lacks a full language server or ranked dependency graph |
| Semantic selection and a deterministic fallback | Natural language handles nuanced intent. A small local classifier makes common decisions reproducible and can be inspected in [router.py](../engine/router.py). It has a bounded English vocabulary and never invokes a provider |
| One root source for each scope | [Client reference](COMPATIBILITY.md) documents the official instruction locations, optional metadata and precedence. Different workspaces may load different sources. Test the active client |
| Bounded verification | One focused regression and actual changes usually provide a stronger signal than another generic review. Raise the bar for authorization, concurrency, schema changes and irreversible effects. Confirm gaps explicitly |

## Workflow inventory

Eight retained [pstack](https://github.com/backnotprop/pstack) workflows are **sharpen, architect, interrogate, how, why, teach, unslop and tdd**. They come from the previous selection with local adaptations. Relevant arena, reasoning and principle notes accompany them. Default execution stays with one agent. The upstream [MIT license](https://github.com/backnotprop/pstack/blob/main/LICENSE) and provenance limitations are in [NOTICE](../NOTICE.md). This is a curated fork of those workflows, not a mirror of every upstream command.

- Reframing, task decomposition and checking assumptions live in sharpen and plan. Blast radius and adversarial review live in interrogate, ss-review and delivery.
- Investigation, root-cause analysis and verification map to diagnose, tdd, verification and performance. Technical writing, decision records and recovery use docs and the templates. TypeScript practices live next to frontend engineering. State diagrams use visualize.
- Personal style toggles, provider switching, background automation, large reviewer fleets, history mining, video generation and automatic tool installation are excluded. They would impose cost, permissions or tooling on unrelated repositories. Formal verification of arbitrary projects is outside scope.
- The frontend build combines site purpose, two design directions, the [17 craft checks](../skills/designer/craft.md), motion, rendered critique and the [resource catalog](../skills/design-library/catalog.md). The catalog links to alternatives without redistributing their code. Ambiguous shorthand for Visualize is marked as a possible match. Review provenance and licenses separately before adopting any external package.
- The previous repo-local map and global guidance are separate installations. This release keeps project-specific knowledge out of the common core and moves generated maps out of source control by default.

## Technical references

- [Django transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/), [QuerySets](https://docs.djangoproject.com/en/5.2/ref/models/querysets/), [PostgreSQL locking](https://www.postgresql.org/docs/current/explicit-locking.html) and [Celery tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html) inform concurrency and retry checks. Confirm the application's installed versions.
- [Redis caching](https://redis.io/learn/howtos/solutions/microservices/caching), [transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) and [OWASP authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) inform source-of-truth, delivery and denied-path checks.
- [WCAG quick reference](https://www.w3.org/WAI/WCAG22/quickref/), [Web Vitals](https://web.dev/articles/vitals), [React state guidance](https://react.dev/learn/you-might-not-need-an-effect), [Next.js metadata](https://nextjs.org/docs/app/getting-started/metadata-and-og-images) and [Playwright practices](https://playwright.dev/docs/best-practices) inform interaction, performance and verification. The design details are contextual recommendations. A static scan cannot establish compliance or frame cadence.

The tests cover local file operations and routing expectations. The [benchmark protocol](../benchmarks/README.md) separates those from model effectiveness.

## Frontend references reviewed 23 December 2026

These are optional sources of ideas. The five short procedures are original ScopeKit guidance. No external rulebook, code, font, brand asset or tool is bundled. The license column records the upstream repository label observed during review. Verify the exact revision and asset rights separately before reuse.

| Primary source | License observed | Integration decision |
| --- | --- | --- |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) · design-taste-frontend | MIT | Compare two compositions using the visitor's action and actual assets in designer. Avoid prescribing a universal style |
| [Vercel skill](https://raw.githubusercontent.com/vercel-labs/agent-skills/main/skills/web-design-guidelines/SKILL.md) and [interface rules](https://github.com/vercel-labs/web-interface-guidelines) | MIT for the rules. Separate skill license unconfirmed | Independent offline review in ui-review. No live rules download. A trusted local pin may supplement it |
| [Awesome DESIGN.md](https://github.com/VoltAgent/awesome-design-md) | MIT | One principle at a time in design-library. Provide an original template and prioritize local decisions |
| [Image to Code](https://github.com/Leonxlnx/imagegen-skills) | MIT | Implement a supplied reference in ss-frontend, compare at matching dimensions and keep generation opt-in |
| [Playwright CLI](https://playwright.dev/docs/getting-started-cli) and [Microsoft repository](https://github.com/microsoft/playwright-cli) | Apache-2.0 | Prefer a trusted installed runner. Use element-level observations in ui-review and keep browser checks separate from the router |

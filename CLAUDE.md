@AGENTS.md

# Codebase Reference for AI Assistants

## Project Purpose

This is an AI-powered website-cloning template. The Next.js + shadcn/ui + Tailwind v4 scaffold is pre-built. To clone a real site, run `/clone-website <url>`. The `src/app/page.tsx` placeholder gets replaced with actual cloned content.

## Repository Layout

```
/
├── src/
│   ├── app/
│   │   ├── layout.tsx        # Root layout — Geist fonts, metadata, body classes
│   │   ├── page.tsx          # Home page (placeholder until /clone-website runs)
│   │   └── globals.css       # Tailwind v4 import + all CSS custom property tokens
│   ├── components/
│   │   └── ui/
│   │       ├── button.tsx    # shadcn/ui Button (CVA variants, @base-ui/react primitives)
│   │       └── icons.tsx     # Extracted SVG icons as React components (created during clone)
│   ├── lib/
│   │   └── utils.ts          # cn() — clsx + tailwind-merge
│   ├── hooks/                # Custom React hooks (empty, add here)
│   └── types/                # TypeScript interfaces (empty, add here)
├── public/
│   ├── images/               # Downloaded images from cloned site
│   ├── videos/               # Downloaded videos from cloned site
│   └── seo/                  # Favicons, OG images, webmanifest
├── docs/
│   ├── research/             # Inspection output: design tokens, component inventory, etc.
│   │   └── INSPECTION_GUIDE.md  # How to reverse-engineer any website (read before cloning)
│   └── design-references/    # Screenshots and visual references
├── scripts/
│   ├── sync-agent-rules.sh   # Propagates AGENTS.md → .clinerules, copilot-instructions, etc.
│   └── sync-skills.mjs       # Propagates SKILL.md → 9 platform-specific skill files
├── .claude/
│   └── skills/clone-website/
│       └── SKILL.md          # Canonical clone-website skill definition (source of truth)
├── .github/
│   ├── workflows/ci.yml      # CI: lint + typecheck + build on push/PR to master
│   ├── copilot-instructions.md  # Auto-generated from AGENTS.md (do not edit manually)
│   └── skills/clone-website/ # Auto-generated from .claude/skills/clone-website/SKILL.md
├── Dockerfile                # Production image (output: standalone)
├── Dockerfile.dev            # Development image with hot reload
├── components.json           # shadcn/ui configuration
└── .nvmrc                    # Pins Node.js to v24
```

## Tech Stack — Important Details

- **Next.js 16.2.1** — has breaking changes vs v14/v15. Read `node_modules/next/dist/docs/` before writing Next.js-specific code.
- **React 19** with strict mode enabled.
- **Tailwind CSS v4** — uses `@import "tailwindcss"` syntax. Do NOT use the old `@tailwind base/components/utilities` directives.
- **`@base-ui/react`** — component primitives (not Radix UI). Used in `src/components/ui/`.
- **OKLCH color space** — all design tokens in `globals.css` use `oklch(...)` values.
- **Node.js ≥ 24** — enforced via `.nvmrc` and `package.json` engines field.
- **`output: "standalone"`** — set in `next.config.ts` for containerized deployments.

## Code Conventions

- **Imports**: always use the `@/` alias (maps to `src/`). Never use relative `../` paths across feature boundaries.
- **Class merging**: always use `cn()` from `@/lib/utils` for conditional Tailwind classes.
- **Component variants**: use CVA (`class-variance-authority`) — see `button.tsx` as the reference pattern.
- **Client components**: add `"use client"` only when the component uses browser APIs, hooks, or event handlers.
- **No inline styles**: never use `style={}` — Tailwind utility classes only.
- **Exports**: named exports for components and utilities; no default exports.
- **Naming**: PascalCase components, camelCase utilities and hooks.
- **No `any`**: TypeScript strict mode is on; fix types properly.
- **2-space indentation** throughout.

## CSS Custom Properties (Design Tokens)

Defined in `src/app/globals.css`. Reference these in components via Tailwind's `bg-background`, `text-foreground`, etc.:

| Category | Variables |
|----------|-----------|
| Colors | `--background`, `--foreground`, `--primary`, `--secondary`, `--muted`, `--accent`, `--destructive`, `--border`, `--input`, `--ring` |
| Radius | `--radius-sm` → `--radius-4xl` |
| Fonts | `--font-sans` (Geist), `--font-mono` (Geist Mono), `--font-heading` |
| Sidebar | `--sidebar-*` variants |
| Charts | `--chart-1` → `--chart-5` |

Dark mode is implemented via a `.dark` class selector overriding all the above variables.

## Development Workflow

```bash
npm run dev        # Start local dev server
npm run lint       # ESLint check
npm run typecheck  # TypeScript check (no emit)
npm run build      # Production build
npm run check      # lint + typecheck + build — run before every commit
```

CI runs `npm run check` automatically on every push/PR to `master`.

## Adding shadcn/ui Components

```bash
npx shadcn add <component-name>
```

Components are installed into `src/components/ui/`. They use `@base-ui/react` primitives and the existing CSS token system automatically.

## Multi-Agent / Worktree Pattern

When orchestrating parallel agent teams:
1. Give each sub-agent its own git worktree branch.
2. Never assign two agents to edit the same file simultaneously.
3. The orchestrator merges all branches at the end and resolves conflicts with full context.

## Maintenance Scripts

| Action | Command |
|--------|---------|
| Edit `AGENTS.md` | Run `bash scripts/sync-agent-rules.sh` to regenerate `.clinerules`, `.github/copilot-instructions.md`, `.continue/rules/project.md`, `.amazonq/rules/project.md` |
| Edit `.claude/skills/clone-website/SKILL.md` | Run `node scripts/sync-skills.mjs` to regenerate skill files for Cursor, Windsurf, Gemini CLI, OpenCode, Augment, Continue, Amazon Q, Codex, and GitHub Copilot |

## CI/CD

GitHub Actions workflow at `.github/workflows/ci.yml`:
- **Triggers**: push to `master`, PR targeting `master`
- **Steps**: checkout → Node 24 setup → `npm ci` → lint → typecheck → build
- **Timeout**: 15 minutes

## Docker Support

```bash
# Production image (uses Next.js standalone output)
docker build -t ai-clone .

# Development image with hot reload
docker build -f Dockerfile.dev -t ai-clone-dev .
docker run -p 3000:3000 -v $(pwd)/src:/app/src ai-clone-dev
```

`next.config.ts` sets `output: "standalone"` — the production image copies only `.next/standalone` and static files; no full `node_modules` needed at runtime.

## The `/clone-website` Skill

Running `/clone-website <url>` triggers a 5-phase pipeline defined in `.claude/skills/clone-website/SKILL.md`:

| Phase | What happens |
|-------|-------------|
| 1. Reconnaissance | Screenshots (desktop/mobile), extract global tokens, sweep all interactions |
| 2. Foundation Build | Update `globals.css` tokens, TypeScript types, extract SVGs to `icons.tsx`, download assets |
| 3. Component Spec & Dispatch | Write per-component spec files, dispatch parallel builder agents in worktrees |
| 4. Page Assembly | Wire components together, implement page-level behaviors, verify `npm run build` passes |
| 5. Visual QA Diff | Side-by-side screenshots, fix discrepancies |

Read `docs/research/INSPECTION_GUIDE.md` before inspecting a target site — it lists every design token, component state, and layout detail to capture.

## Platform Ecosystem

This repo ships agent configuration for 13+ tools, all auto-generated from two source-of-truth files:

| Source of truth | Sync command | Generates |
|----------------|--------------|-----------|
| `AGENTS.md` | `bash scripts/sync-agent-rules.sh` | `.clinerules`, `.github/copilot-instructions.md`, `.continue/rules/project.md`, `.amazonq/rules/project.md` |
| `.claude/skills/clone-website/SKILL.md` | `node scripts/sync-skills.mjs` | Cursor, Windsurf, Gemini CLI, OpenCode, Augment, Continue, Amazon Q, Codex, GitHub Copilot skill files |

**Never edit platform-specific files directly** — always edit the source and run the sync script.

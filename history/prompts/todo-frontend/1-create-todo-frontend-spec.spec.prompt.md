---
id: 1
title: Create Todo Frontend Spec
stage: spec
date_iso: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: todo-frontend
branch: 1-todo-frontend
user: user
command: /sp.specify
labels: ["spec", "frontend", "todo-app", "ui"]
link_spec: ./1-create-todo-frontend-spec.spec.prompt.md
link_ticket: null
link_adr: null
link_pr: null
files_yaml:
  - "specs/1-todo-frontend/spec.md"
  - "specs/1-todo-frontend/checklists/requirements.md"
  - "history/prompts/todo-frontend/1-create-todo-frontend-spec.spec.prompt.md"
tests_yaml: []
---

# Create Todo Frontend Spec

## Prompt Text

```
You are an expert Next.js + Tailwind CSS + TypeScript UI engineer who specializes in clean, modern, professional and highly-polished user interfaces.

I want the frontend of a multi-user Todo application to look and feel **premium**, **beautiful**, **professional** and **delightful** — similar to the best modern productivity apps (Linear, Notion, Todoist premium, Superhuman style).

Requirements summary:
• Next.js App Router (app/ folder)
• TypeScript everywhere
• Tailwind CSS + dark mode support
• shadcn/ui components (or Radix + Tailwind if shadcn not installed yet)
• lucide-react icons
• sonner for toasts
• react-hook-form + zod for forms
• Better Auth / next-auth style session handling (useSession, signIn, signOut)
• Protected routes + auth redirect
• Responsive (mobile-first, excellent tablet & desktop experience)
• Smooth micro-interactions (hover, focus, loading states, transitions)
• Consistent typography, spacing, color system
• Professional color palette (neutral grays + one accent color)

Core screens to implement (priority order):

1. /login      → clean minimal login form + signup link
2. /signup     → similar to login but with name field
3. /           → if logged in → redirect to /tasks, else → nice hero / login CTA
4. /tasks      → main task list view
   • Header with user avatar/initials + logout
   • Add task floating action button or top input
   • Task cards / list items with:
     • Checkbox (completed ↔ pending)
     • Title + optional description preview
     • Due date / priority pill if added later
     • Hover menu: edit / delete
   • Empty state illustration + CTA
   • Skeleton loading state
   • Filter: all / active / completed (tabs or dropdown)
5. /tasks/new  → full create task form (title required, description textarea, submit)
6. /tasks/[id] → view + edit single task (same form, prefilled)

Visual & UX guidelines – follow these strictly:

• Color system:
  - background: white / slate-950 (dark)
  - surface: slate-50 / slate-900
  - accent: indigo-600 / indigo-500 (primary button, checkbox checked)
  - text-primary: slate-900 / slate-100
  - text-secondary: slate-600 / slate-400
  - danger: rose-600

• Typography:
  - font-sans (inter or default system font)
  - headings: font-semibold tracking-tight
  - body: text-base leading-6

• Spacing & layout:
  - Consistent 4px / 8px scale
  - Cards: rounded-xl shadow-sm hover:shadow-md transition-shadow
  - Buttons: rounded-lg px-4 py-2 font-medium transition-colors

• Animations:
  - subtle scale on hover (hover:scale-[1.02])
  - checkbox checkmark animation
  - fade-in on page load / data fetch
  - loading spinner with pulse

• Loading & states:
  - Skeleton UI for list (gray blocks with pulse animation)
  - Optimistic updates on checkbox toggle
  - Error toasts + retry button
  - Disabled states on forms during submit

• Mobile experience:
  - Bottom fixed add button on mobile
  - Swipe to delete (optional nice-to-have)
  - Large touch targets

Please generate the following folder structure and files with beautiful, production-grade UI:

app/
├── (auth)/
│   ├── login/
│   │   └── page.tsx
│   ├── signup/
│   │   └── page.tsx
├── (app)/
│   ├── layout.tsx               ← protected layout with session check
│   ├── tasks/
│   │   ├── page.tsx             ← task list
│   │   ├── new/
│   │   │   └── page.tsx
│   │   └── [id]/
│   │       └── page.tsx
├── layout.tsx                   ← root layout
├── page.tsx                     ← home / redirect
├── globals.css
components/
├── ui/                          ← shadcn/ui components if used
├── TaskCard.tsx
├── TaskForm.tsx
├── EmptyTasks.tsx
├── Navbar.tsx
├── ThemeProvider.tsx (if needed)
lib/
└── api.ts                       ← typed fetch wrapper with auth header

Rules:
• Use modern Tailwind patterns (arbitrary values when needed)
• Make it look expensive & premium (subtle shadows, good contrast, micro-animations)
• Zero visual bugs (no jumping layout, proper overflow handling)
• Accessible (focus states, aria-labels, semantic HTML)
• File-by-file output with complete code + short explanation why certain choices were made

Start by generating:
1. Root layout + theme setup
2. Protected layout with auth redirect
3. Navbar component
4. Login page
5. Task list page (/tasks)

Then continue with other pages if I say "next".

Go.
```

## Response Text

Created a comprehensive specification for the premium multi-user Todo application frontend. The specification includes:

- Overview of the premium web interface requirements
- Detailed user stories covering authentication, task management, and UI interactions
- Functional requirements for authentication system, task management, filtering, and UI
- Non-functional requirements for performance, usability, and security
- Success criteria with measurable user experience and technical metrics
- Key entities (User and Task) with their attributes
- Assumptions about user environment and backend availability
- Open questions about validation rules and additional task properties

The specification maintains a technology-agnostic approach while focusing on user value and business needs. Implementation details were abstracted to focus on functional requirements and user experience outcomes.

## Outcome

Successfully created a comprehensive feature specification that defines the requirements for the premium Todo application frontend. The specification is ready for the planning phase and addresses all the core functionality requested in the original prompt.
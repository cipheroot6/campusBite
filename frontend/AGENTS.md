# frontend — React 18 and Vite client for campus dining

**Score:** 12 — Dedicated web frontend with role-partitioned portals for students, staff, and admins

## OVERVIEW
Single-page application constructed with React 18, Vite, Tailwind CSS, TanStack Query, and Radix UI primitives, featuring distinct interface flows for student ordering, canteen staff kitchen display, and administrator analytics.

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| Root shell & routing | `src/App.tsx`, `src/main.tsx` | Route definitions and QueryClient provider wrapper |
| UI presentation primitives | `src/components/ui/` | Radix-based buttons, dialogs, dropdowns, switches |
| Student portal components | `src/components/student/` | Menu item cards, cart drawer, order tracking widgets |
| Staff & kitchen displays | `src/components/staff/` | Real-time kitchen order cards and status toggle controls |
| Administrator panels | `src/components/admin/` | Sales analytics, vendor management, menu item editors |
| Role-partitioned pages | `src/pages/` | `student/`, `staff/`, `admin/`, and `auth/` route views |
| API integration & hooks | `src/lib/`, `src/hooks/` | Axios HTTP client instance and custom mutation hooks |
| Domain TypeScript types | `src/types/index.ts` | Shared models for User, MenuItem, Order, and Cart |

## CONVENTIONS
- **Path Aliasing**: Root alias `@/` configured in `tsconfig.json` and `vite.config.ts`.
- **Server State Management**: Asynchronous data retrieval strictly handled via `@tanstack/react-query`.
- **Role Isolation**: Components and pages are strictly segregated by user role (`student`, `staff`, `admin`).
- **Tailwind v3 Styling**: Styled with standard utility classes and `tailwindcss-animate` transitions.

## ANTI-PATTERNS (THIS PROJECT)
- **Direct Fetch Inside Components**: Avoid bare `axios` calls directly in JSX components; encapsulate in custom hooks.
- **Unchecked Roles**: Never render admin/staff views without client-side and server-side role validation.
- **Any Types**: Avoid TypeScript `any` annotations; map all domain responses to `src/types/index.ts`.

## COMMANDS
```bash
npm run dev      # Start Vite local development server on :5173
npm run build    # Build optimized production bundle
npm run lint     # Execute Oxlint and ESLint checks
npm run preview  # Preview compiled production build
```

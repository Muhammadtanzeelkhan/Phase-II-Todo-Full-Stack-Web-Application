# Frontend Quickstart Guide: Todo Application

## Development Setup

### Prerequisites
- Node.js 18+ installed
- Package manager (npm, yarn, or pnpm)
- Better Auth configured for frontend

### Initial Setup
1. Install required dependencies:
```bash
npm install lucide-react sonner react-hook-form zod @hookform/resolvers
```

2. Verify Tailwind CSS and shadcn/ui are configured in the project

3. Ensure Better Auth is properly set up for session management

### Environment Variables
Make sure the following environment variables are available:
- `NEXT_PUBLIC_BETTER_AUTH_URL` - Backend URL for Better Auth
- `NEXT_PUBLIC_BETTER_AUTH_TOKEN` - Auth token if required

## Running the Application

### Development Mode
```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

Application will be available at http://localhost:3000

### Building for Production
```bash
npm run build
```

## Key Architecture Patterns

### API Calls
All API requests should go through `lib/api.ts`:
```typescript
import { authenticatedFetch } from '@/lib/api';

// Example usage
const response = await authenticatedFetch('/api/user/tasks');
```

### Component Structure
- Place reusable components in `/components`
- UI-specific components in `/components/ui` (shadcn components)
- Page-specific components in their respective page directories

### Form Handling
Use react-hook-form with Zod for validation:
```typescript
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { taskSchema } from '@/lib/schemas';
```

### Authentication
All protected routes use the (app) router layout with session checking:
- Unauthenticated users are redirected to `/login`
- Sessions are managed via Better Auth hooks

## File Organization

### Page Structure
- `(auth)/` - Public routes (login, signup)
- `(app)/` - Protected routes (tasks, dashboard)
- Root pages - Home and catch-all routes

### Component Categories
- `components/ui` - Reusable UI components (buttons, inputs, etc.)
- `components` - Business logic components (TaskCard, TaskForm, etc.)

## Styling Guidelines

### Tailwind CSS
- Use consistent spacing (4px grid system: space-1=4px, space-2=8px, etc.)
- Follow the color palette defined in globals.css
- Implement dark mode using `dark:` variants

### Responsive Design
- Mobile-first approach
- Use breakpoints consistently:
  - `sm:` for 640px+
  - `md:` for 768px+
  - `lg:` for 1024px+
  - `xl:` for 1280px+

## Testing Considerations

### Component Testing
- Test UI components in isolation
- Mock API calls and authentication
- Verify accessibility attributes

### Integration Points
- Verify API endpoint integration
- Test authentication flow
- Confirm error handling works properly

## Performance Optimization

### Critical Path
1. Implement proper loading states
2. Use React.memo for expensive components
3. Optimize images with Next.js Image component
4. Implement proper skeleton loading for task lists

### Bundle Size
- Lazy load non-critical components
- Use code splitting for larger features
- Optimize third-party library usage
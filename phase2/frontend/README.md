# Phase II Frontend - Todo Management Web Application

Next.js 16+ App Router frontend for the multi-user todo management application.

## T010, T086 - Setup & Deployment Instructions

### Prerequisites

- Node.js 20+
- npm
- Phase II Backend running at `http://localhost:8000`
- PostgreSQL database (for Better Auth)

### Installation

```bash
# Install dependencies
npm install

# Copy environment variables
cp .env.example .env.local
# Edit .env.local with your values

# Start development server
npm run dev
```

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_BASE_URL` | Backend API base URL | `http://localhost:8000/api/v1` |
| `NEXT_PUBLIC_BETTER_AUTH_URL` | Better Auth URL | `http://localhost:3000/api/auth` |
| `BETTER_AUTH_SECRET` | Better Auth secret (generate with `openssl rand -base64 32`) | - |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@localhost:5432/hackathon_todo` |

### Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint

### Tech Stack

- **Framework**: Next.js 16+ with App Router
- **Language**: TypeScript 5+ (strict mode)
- **Styling**: Tailwind CSS 4+
- **UI Components**: shadcn/ui (Radix UI + Tailwind)
- **Authentication**: Better Auth
- **Forms**: React Hook Form + Zod
- **State**: Server Components + local state

### Project Structure

```
frontend/
├── app/                    # Next.js App Router
│   ├── (auth)/             # Auth route group (public)
│   ├── (dashboard)/        # Dashboard route group (protected)
│   └── api/auth/           # Better Auth API routes
├── components/
│   ├── ui/                 # shadcn/ui components
│   ├── features/           # Feature-specific components
│   └── shared/             # Shared components
├── lib/                    # Utilities and configuration
│   ├── api-client.ts       # Centralized API client
│   ├── auth.ts             # Better Auth configuration
│   └── types/              # TypeScript type definitions
└── hooks/                  # Custom React hooks
```

### Architecture Principles

1. **Server Components by default** - Use Client Components only for interactivity
2. **Centralized API client** - All backend requests go through `lib/api-client.ts`
3. **Better Auth** - All authentication handled by Better Auth
4. **Mobile-first** - Responsive design with Tailwind breakpoints
5. **Accessibility** - WCAG 2.1 Level AA compliance

---

## T086 - Deployment Guide

### Production Build

```bash
# Build the application
npm run build

# Start production server
npm run start
```

### Deployment Checklist

1. **Environment Variables**
   - [ ] Set `NEXT_PUBLIC_API_BASE_URL` to production backend URL
   - [ ] Set `NEXT_PUBLIC_BETTER_AUTH_URL` to production auth URL
   - [ ] Generate and set `BETTER_AUTH_SECRET` (keep secret!)
   - [ ] Set `DATABASE_URL` to production PostgreSQL connection

2. **Backend Configuration**
   - [ ] Ensure backend CORS allows your frontend domain
   - [ ] Verify backend API is accessible from frontend URL
   - [ ] Test authentication flow end-to-end

3. **Build Verification**
   - [ ] Run `npm run build` successfully
   - [ ] Run `npm run lint` with no errors
   - [ ] Test production build locally with `npm run start`

4. **Platform-Specific**
   - **Vercel**: Environment variables in project settings
   - **Docker**: Use `.env` file or environment injection
   - **Other**: Configure environment variables per platform

### Vercel Deployment

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Set environment variables in Vercel dashboard
```

### Docker Deployment

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
EXPOSE 3000
CMD ["node", "server.js"]
```

### Security Considerations

- Never commit `.env.local` or any file with secrets
- Use HTTPS in production
- Ensure `BETTER_AUTH_SECRET` is long and random (32+ chars)
- Verify CORS configuration is restrictive

### Troubleshooting

| Issue | Solution |
|-------|----------|
| 401 Unauthorized | Check JWT token, verify `DATABASE_URL`, ensure backend accepts token |
| CORS errors | Backend must allow frontend origin |
| Missing env vars | Check `.env.local` exists, restart dev server |
| Hydration errors | Avoid conditional rendering based on client-only state |

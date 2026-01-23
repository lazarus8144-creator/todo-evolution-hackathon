// T022 - Next.js proxy for route handling
// Auth is handled client-side with localStorage JWT tokens

import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function proxy(_request: NextRequest) {
  // Since we use localStorage for JWT tokens (not cookies),
  // auth check must happen client-side. Middleware just passes through.
  return NextResponse.next();
}

export const config = {
  matcher: ['/login', '/signup', '/tasks/:path*'],
};

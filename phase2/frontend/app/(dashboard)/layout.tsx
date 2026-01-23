// Enhanced Dashboard layout with subtle background effects

'use client';

import Header from '@/components/shared/Header';
import { AuthGuard } from '@/components/shared/AuthGuard';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <AuthGuard>
      <div className="min-h-screen flex flex-col relative">
        {/* Subtle animated background */}
        <div className="fixed inset-0 overflow-hidden pointer-events-none -z-10">
          <div className="absolute -top-[40%] -right-[20%] w-[60%] h-[60%] rounded-full bg-primary/5 blur-[100px] animate-float-slow" />
          <div
            className="absolute -bottom-[30%] -left-[20%] w-[50%] h-[50%] rounded-full bg-accent/5 blur-[100px] animate-float-slow"
            style={{ animationDelay: '-7s' }}
          />
          {/* Subtle dot pattern */}
          <div className="absolute inset-0 bg-dots opacity-30" />
        </div>

        <Header />
        <main className="flex-1 container mx-auto px-4 py-8 max-w-6xl">
          {children}
        </main>

        {/* Footer */}
        <footer className="border-t border-border/40 py-4">
          <div className="container mx-auto px-4 max-w-6xl">
            <p className="text-center text-sm text-muted-foreground">
              Built with love using Next.js, Tailwind CSS, and AI
            </p>
          </div>
        </footer>
      </div>
    </AuthGuard>
  );
}

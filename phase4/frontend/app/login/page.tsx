// Stunning Login page with animated backgrounds and modern design

'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import LoginForm from '@/components/features/auth/LoginForm';
import { ThemeToggle } from '@/components/shared/ThemeToggle';
import { CheckSquare, Sparkles, Shield, Zap, ArrowRight } from 'lucide-react';

export default function LoginPage() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <div className="min-h-screen flex relative overflow-hidden">
      {/* Animated background orbs */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div
          className="glow-orb w-[600px] h-[600px] -top-48 -left-48 bg-primary/30"
          style={{ animationDelay: '0s' }}
        />
        <div
          className="glow-orb w-[500px] h-[500px] top-1/2 -right-48 bg-accent/25"
          style={{ animationDelay: '-5s' }}
        />
        <div
          className="glow-orb w-[400px] h-[400px] -bottom-32 left-1/3 bg-chart-2/20"
          style={{ animationDelay: '-10s' }}
        />
      </div>

      {/* Left side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 gradient-primary relative overflow-hidden">
        {/* Animated background patterns */}
        <div className="absolute inset-0">
          {/* Floating shapes */}
          <div className="absolute top-20 left-20 w-72 h-72 rounded-full bg-white/10 blur-3xl animate-float-slow" />
          <div
            className="absolute bottom-20 right-20 w-96 h-96 rounded-full bg-white/10 blur-3xl animate-float-slow"
            style={{ animationDelay: '-3s' }}
          />
          <div
            className="absolute top-1/2 left-1/2 w-64 h-64 rounded-full bg-white/5 blur-2xl animate-float"
            style={{ animationDelay: '-1.5s' }}
          />

          {/* Grid pattern overlay */}
          <div className="absolute inset-0 bg-grid opacity-20" />

          {/* Animated gradient overlay */}
          <div className="absolute inset-0 bg-gradient-to-br from-transparent via-white/5 to-transparent animate-gradient" />
        </div>

        <div className="relative z-10 flex flex-col justify-center px-12 xl:px-20 text-white">
          {/* Logo with glow */}
          <div
            className={`flex items-center gap-3 mb-12 ${mounted ? 'animate-fade-in-down' : 'opacity-0'}`}
          >
            <div className="w-14 h-14 rounded-2xl bg-white/20 flex items-center justify-center backdrop-blur-sm shadow-2xl shadow-black/20 animate-glow-pulse">
              <CheckSquare className="w-8 h-8" />
            </div>
            <span className="text-3xl font-bold tracking-tight">TodoApp</span>
          </div>

          <h1
            className={`text-4xl xl:text-5xl 2xl:text-6xl font-bold leading-tight mb-6 ${mounted ? 'animate-fade-in-up' : 'opacity-0'}`}
            style={{ animationDelay: '0.1s' }}
          >
            Manage your tasks
            <br />
            <span className="text-white/90">with the power of AI</span>
          </h1>
          <p
            className={`text-lg xl:text-xl text-white/80 mb-12 max-w-md leading-relaxed ${mounted ? 'animate-fade-in-up' : 'opacity-0'}`}
            style={{ animationDelay: '0.2s' }}
          >
            Stay organized and boost your productivity with intelligent task
            management and natural language commands.
          </p>

          {/* Features with animations */}
          <div className="space-y-5">
            {[
              {
                icon: Sparkles,
                title: 'AI-Powered Assistant',
                desc: 'Manage tasks with natural language',
                delay: '0.3s',
              },
              {
                icon: Shield,
                title: 'Secure & Private',
                desc: 'Your data is encrypted and safe',
                delay: '0.4s',
              },
              {
                icon: Zap,
                title: 'Lightning Fast',
                desc: 'Instant sync across all devices',
                delay: '0.5s',
              },
            ].map((feature, index) => (
              <div
                key={index}
                className={`flex items-center gap-4 group ${mounted ? 'animate-slide-in-left' : 'opacity-0'}`}
                style={{ animationDelay: feature.delay }}
              >
                <div className="w-12 h-12 rounded-xl bg-white/10 flex items-center justify-center backdrop-blur-sm transition-all duration-300 group-hover:bg-white/20 group-hover:scale-110">
                  <feature.icon className="w-6 h-6" />
                </div>
                <div>
                  <p className="font-semibold text-lg">{feature.title}</p>
                  <p className="text-sm text-white/70">{feature.desc}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Bottom decoration */}
          <div className="absolute bottom-8 left-12 right-12 flex items-center gap-4 text-white/50 text-sm">
            <div className="flex -space-x-2">
              {[...Array(4)].map((_, i) => (
                <div
                  key={i}
                  className="w-8 h-8 rounded-full bg-white/20 border-2 border-white/30 flex items-center justify-center text-xs font-medium"
                >
                  {String.fromCharCode(65 + i)}
                </div>
              ))}
            </div>
            <span>Join 10,000+ productive users</span>
          </div>
        </div>
      </div>

      {/* Right side - Form */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-8 bg-background relative">
        {/* Subtle background pattern */}
        <div className="absolute inset-0 bg-dots opacity-50" />

        {/* Theme toggle */}
        <div className="absolute top-4 right-4 z-10">
          <ThemeToggle />
        </div>

        <div
          className={`w-full max-w-md relative z-10 ${mounted ? 'animate-fade-in-scale' : 'opacity-0'}`}
        >
          {/* Mobile logo */}
          <div className="lg:hidden flex items-center justify-center gap-3 mb-8">
            <div className="w-12 h-12 rounded-xl gradient-primary flex items-center justify-center shadow-lg shadow-primary/30">
              <CheckSquare className="w-6 h-6 text-white" />
            </div>
            <span className="text-2xl font-bold">
              <span className="text-gradient">Todo</span>
              <span className="text-muted-foreground">App</span>
            </span>
          </div>

          {/* Card container */}
          <div className="bg-card/80 backdrop-blur-xl rounded-3xl p-8 sm:p-10 shadow-2xl shadow-black/5 border border-border/50">
            <div className="text-center mb-8">
              <h2 className="text-2xl sm:text-3xl font-bold bg-gradient-to-r from-foreground to-foreground/70 bg-clip-text">
                Welcome back
              </h2>
              <p className="text-muted-foreground mt-2">
                Sign in to continue to your account
              </p>
            </div>

            <LoginForm />

            {/* Divider */}
            <div className="relative my-8">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-border" />
              </div>
              <div className="relative flex justify-center text-xs uppercase">
                <span className="bg-card px-4 text-muted-foreground">
                  New here?
                </span>
              </div>
            </div>

            {/* Sign up link */}
            <Link
              href="/signup"
              className="group flex items-center justify-center gap-2 w-full py-3 px-4 rounded-xl border-2 border-dashed border-border hover:border-primary/50 hover:bg-primary/5 transition-all duration-300"
            >
              <span className="font-medium">Create an account</span>
              <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
            </Link>
          </div>

          {/* Footer text */}
          <p className="text-center text-xs text-muted-foreground mt-6">
            By signing in, you agree to our{' '}
            <Link href="#" className="underline hover:text-foreground">
              Terms of Service
            </Link>{' '}
            and{' '}
            <Link href="#" className="underline hover:text-foreground">
              Privacy Policy
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}

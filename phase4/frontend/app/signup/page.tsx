// Stunning Signup page with animated backgrounds

'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import SignupForm from '@/components/features/auth/SignupForm';
import { ThemeToggle } from '@/components/shared/ThemeToggle';
import { CheckSquare, ArrowLeft, Rocket, Users, Zap } from 'lucide-react';

export default function SignupPage() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <div className="min-h-screen flex relative overflow-hidden">
      {/* Animated background orbs */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div
          className="glow-orb w-[500px] h-[500px] -top-32 -right-32 bg-accent/30"
          style={{ animationDelay: '0s' }}
        />
        <div
          className="glow-orb w-[600px] h-[600px] top-1/2 -left-48 bg-primary/25"
          style={{ animationDelay: '-5s' }}
        />
        <div
          className="glow-orb w-[400px] h-[400px] -bottom-48 right-1/3 bg-chart-3/20"
          style={{ animationDelay: '-10s' }}
        />
      </div>

      {/* Left side - Form */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-8 bg-background relative">
        {/* Subtle background pattern */}
        <div className="absolute inset-0 bg-dots opacity-50" />

        {/* Theme toggle */}
        <div className="absolute top-4 right-4 z-10">
          <ThemeToggle />
        </div>

        {/* Back to login */}
        <Link
          href="/login"
          className="absolute top-4 left-4 z-10 flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          Back to login
        </Link>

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
              <h2 className="text-2xl sm:text-3xl font-bold">Create your account</h2>
              <p className="text-muted-foreground mt-2">
                Join thousands of productive users
              </p>
            </div>

            <SignupForm />
          </div>

          {/* Footer text */}
          <p className="text-center text-xs text-muted-foreground mt-6">
            By signing up, you agree to our{' '}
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

      {/* Right side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 gradient-secondary relative overflow-hidden">
        {/* Animated background patterns */}
        <div className="absolute inset-0">
          <div className="absolute top-20 right-20 w-72 h-72 rounded-full bg-white/10 blur-3xl animate-float-slow" />
          <div
            className="absolute bottom-20 left-20 w-96 h-96 rounded-full bg-white/10 blur-3xl animate-float-slow"
            style={{ animationDelay: '-3s' }}
          />
          <div className="absolute inset-0 bg-grid opacity-20" />
        </div>

        <div className="relative z-10 flex flex-col justify-center px-12 xl:px-20 text-white">
          {/* Logo */}
          <div
            className={`flex items-center gap-3 mb-12 ${mounted ? 'animate-fade-in-down' : 'opacity-0'}`}
          >
            <div className="w-14 h-14 rounded-2xl bg-white/20 flex items-center justify-center backdrop-blur-sm shadow-2xl shadow-black/20">
              <CheckSquare className="w-8 h-8" />
            </div>
            <span className="text-3xl font-bold tracking-tight">TodoApp</span>
          </div>

          <h1
            className={`text-4xl xl:text-5xl 2xl:text-6xl font-bold leading-tight mb-6 ${mounted ? 'animate-fade-in-up' : 'opacity-0'}`}
            style={{ animationDelay: '0.1s' }}
          >
            Start your
            <br />
            <span className="text-white/90">productivity journey</span>
          </h1>
          <p
            className={`text-lg xl:text-xl text-white/80 mb-12 max-w-md leading-relaxed ${mounted ? 'animate-fade-in-up' : 'opacity-0'}`}
            style={{ animationDelay: '0.2s' }}
          >
            Join a community of people who use AI to manage their tasks
            smarter and achieve more every day.
          </p>

          {/* Benefits */}
          <div className="space-y-5">
            {[
              {
                icon: Rocket,
                title: 'Get Started in Seconds',
                desc: 'No credit card required',
                delay: '0.3s',
              },
              {
                icon: Users,
                title: 'Join 10,000+ Users',
                desc: 'Trusted by productive people',
                delay: '0.4s',
              },
              {
                icon: Zap,
                title: 'Free Forever Plan',
                desc: 'All core features included',
                delay: '0.5s',
              },
            ].map((feature, index) => (
              <div
                key={index}
                className={`flex items-center gap-4 group ${mounted ? 'animate-slide-in-right' : 'opacity-0'}`}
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
        </div>
      </div>
    </div>
  );
}

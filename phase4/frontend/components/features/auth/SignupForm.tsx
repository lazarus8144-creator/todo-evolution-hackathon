// Enhanced SignupForm with stunning visual design

'use client';

import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { toast } from 'sonner';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { signupSchema, SignupFormData } from '@/lib/validations/auth';
import { signUp, isAuthenticated } from '@/lib/auth-client';
import { Mail, Lock, User, Loader2, Eye, EyeOff, ArrowRight, Sparkles } from 'lucide-react';

export default function SignupForm() {
  const router = useRouter();
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<SignupFormData>({
    resolver: zodResolver(signupSchema),
  });

  // Redirect if already authenticated
  useEffect(() => {
    if (isAuthenticated()) {
      router.push('/tasks');
    }
  }, [router]);

  const onSubmit = async (data: SignupFormData) => {
    try {
      await signUp.email({
        email: data.email,
        password: data.password,
        name: data.name,
      });

      toast.success('Welcome to TodoApp!', {
        icon: <Sparkles className="w-4 h-4 text-primary" />,
        description: 'Your account has been created successfully.',
      });

      router.push('/tasks');
      router.refresh();
    } catch (error) {
      toast.error('Signup failed', {
        description:
          error instanceof Error
            ? error.message
            : 'An account with this email may already exist',
      });
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      {/* Name field */}
      <div className="space-y-2">
        <label
          htmlFor="name"
          className="block text-sm font-medium text-foreground/80"
        >
          Full name
        </label>
        <div className="relative group">
          <div className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors">
            <User className="w-5 h-5" />
          </div>
          <Input
            id="name"
            type="text"
            autoComplete="name"
            placeholder="John Doe"
            className="h-12 pl-12 pr-4 text-base bg-background/50 border-2 border-border/50 rounded-xl transition-all duration-300 focus:border-primary focus:bg-background focus:shadow-lg focus:shadow-primary/10 hover:border-border"
            {...register('name')}
            aria-invalid={errors.name ? 'true' : 'false'}
            aria-describedby={errors.name ? 'name-error' : undefined}
          />
        </div>
        {errors.name && (
          <p
            id="name-error"
            className="text-sm text-destructive flex items-center gap-1.5 animate-fade-in"
            role="alert"
          >
            <span className="w-1 h-1 rounded-full bg-destructive" />
            {errors.name.message}
          </p>
        )}
      </div>

      {/* Email field */}
      <div className="space-y-2">
        <label
          htmlFor="email"
          className="block text-sm font-medium text-foreground/80"
        >
          Email address
        </label>
        <div className="relative group">
          <div className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors">
            <Mail className="w-5 h-5" />
          </div>
          <Input
            id="email"
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
            className="h-12 pl-12 pr-4 text-base bg-background/50 border-2 border-border/50 rounded-xl transition-all duration-300 focus:border-primary focus:bg-background focus:shadow-lg focus:shadow-primary/10 hover:border-border"
            {...register('email')}
            aria-invalid={errors.email ? 'true' : 'false'}
            aria-describedby={errors.email ? 'email-error' : undefined}
          />
        </div>
        {errors.email && (
          <p
            id="email-error"
            className="text-sm text-destructive flex items-center gap-1.5 animate-fade-in"
            role="alert"
          >
            <span className="w-1 h-1 rounded-full bg-destructive" />
            {errors.email.message}
          </p>
        )}
      </div>

      {/* Password field */}
      <div className="space-y-2">
        <label
          htmlFor="password"
          className="block text-sm font-medium text-foreground/80"
        >
          Password
        </label>
        <div className="relative group">
          <div className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors">
            <Lock className="w-5 h-5" />
          </div>
          <Input
            id="password"
            type={showPassword ? 'text' : 'password'}
            autoComplete="new-password"
            placeholder="At least 8 characters"
            className="h-12 pl-12 pr-12 text-base bg-background/50 border-2 border-border/50 rounded-xl transition-all duration-300 focus:border-primary focus:bg-background focus:shadow-lg focus:shadow-primary/10 hover:border-border"
            {...register('password')}
            aria-invalid={errors.password ? 'true' : 'false'}
            aria-describedby={errors.password ? 'password-error' : undefined}
          />
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
            aria-label={showPassword ? 'Hide password' : 'Show password'}
          >
            {showPassword ? (
              <EyeOff className="w-5 h-5" />
            ) : (
              <Eye className="w-5 h-5" />
            )}
          </button>
        </div>
        {errors.password && (
          <p
            id="password-error"
            className="text-sm text-destructive flex items-center gap-1.5 animate-fade-in"
            role="alert"
          >
            <span className="w-1 h-1 rounded-full bg-destructive" />
            {errors.password.message}
          </p>
        )}
      </div>

      {/* Confirm Password field */}
      <div className="space-y-2">
        <label
          htmlFor="confirmPassword"
          className="block text-sm font-medium text-foreground/80"
        >
          Confirm password
        </label>
        <div className="relative group">
          <div className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground group-focus-within:text-primary transition-colors">
            <Lock className="w-5 h-5" />
          </div>
          <Input
            id="confirmPassword"
            type={showConfirmPassword ? 'text' : 'password'}
            autoComplete="new-password"
            placeholder="Confirm your password"
            className="h-12 pl-12 pr-12 text-base bg-background/50 border-2 border-border/50 rounded-xl transition-all duration-300 focus:border-primary focus:bg-background focus:shadow-lg focus:shadow-primary/10 hover:border-border"
            {...register('confirmPassword')}
            aria-invalid={errors.confirmPassword ? 'true' : 'false'}
            aria-describedby={
              errors.confirmPassword ? 'confirmPassword-error' : undefined
            }
          />
          <button
            type="button"
            onClick={() => setShowConfirmPassword(!showConfirmPassword)}
            className="absolute right-4 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground transition-colors"
            aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
          >
            {showConfirmPassword ? (
              <EyeOff className="w-5 h-5" />
            ) : (
              <Eye className="w-5 h-5" />
            )}
          </button>
        </div>
        {errors.confirmPassword && (
          <p
            id="confirmPassword-error"
            className="text-sm text-destructive flex items-center gap-1.5 animate-fade-in"
            role="alert"
          >
            <span className="w-1 h-1 rounded-full bg-destructive" />
            {errors.confirmPassword.message}
          </p>
        )}
      </div>

      {/* Submit button */}
      <Button
        type="submit"
        className="w-full h-12 text-base font-semibold gradient-primary text-white border-0 rounded-xl shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/30 hover:opacity-95 transition-all duration-300 btn-glow btn-ripple mt-6"
        disabled={isSubmitting}
      >
        {isSubmitting ? (
          <span className="flex items-center gap-2">
            <Loader2 className="w-5 h-5 animate-spin" />
            Creating account...
          </span>
        ) : (
          <span className="flex items-center gap-2">
            Get Started
            <ArrowRight className="w-5 h-5" />
          </span>
        )}
      </Button>

      {/* Login link */}
      <p className="text-center text-sm text-muted-foreground mt-4">
        Already have an account?{' '}
        <Link
          href="/login"
          className="text-primary font-medium hover:underline"
        >
          Sign in
        </Link>
      </p>
    </form>
  );
}

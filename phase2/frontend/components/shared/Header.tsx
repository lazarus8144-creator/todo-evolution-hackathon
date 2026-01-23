// Polished Header with stunning design and smooth animations

'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter, usePathname } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { signOut } from '@/lib/auth-client';
import { toast } from 'sonner';
import { ThemeToggle } from '@/components/shared/ThemeToggle';
import {
  CheckSquare,
  Plus,
  LogOut,
  Sparkles,
  Menu,
  X,
  LayoutDashboard,
} from 'lucide-react';

export default function Header() {
  const router = useRouter();
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleLogout = async () => {
    try {
      await signOut();
      toast.success('See you soon!', {
        description: 'You have been logged out successfully.',
      });
      router.push('/login');
      router.refresh();
    } catch {
      toast.error('Failed to log out');
    }
  };

  const isActive = (path: string) =>
    pathname === path || pathname?.startsWith(path + '/');

  const navLinks = [
    { href: '/tasks', icon: LayoutDashboard, label: 'Tasks' },
    { href: '/chat', icon: Sparkles, label: 'AI Chat' },
  ];

  return (
    <header className="sticky top-0 z-50 border-b border-border/40 bg-background/80 backdrop-blur-xl supports-[backdrop-filter]:bg-background/60">
      <div className="container mx-auto px-4 max-w-6xl">
        <nav className="flex h-16 items-center justify-between gap-4">
          {/* Logo */}
          <Link href="/tasks" className="flex items-center gap-2.5 group">
            <div className="relative">
              <div className="w-10 h-10 rounded-xl gradient-primary flex items-center justify-center shadow-lg shadow-primary/20 transition-all duration-300 group-hover:shadow-primary/40 group-hover:scale-105">
                <CheckSquare className="w-5 h-5 text-white" />
              </div>
              {/* Glow effect */}
              <div className="absolute inset-0 w-10 h-10 rounded-xl gradient-primary opacity-0 blur-lg transition-opacity duration-300 group-hover:opacity-50" />
            </div>
            <div className="hidden sm:block">
              <span className="text-xl font-bold">
                <span className="text-gradient">Todo</span>
                <span className="text-foreground/70 font-medium">App</span>
              </span>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center gap-1 p-1 rounded-xl bg-muted/50">
            {navLinks.map((link) => (
              <Link key={link.href} href={link.href}>
                <Button
                  variant="ghost"
                  size="sm"
                  className={`gap-2 h-9 px-4 rounded-lg transition-all duration-200 ${
                    isActive(link.href)
                      ? 'bg-background shadow-sm text-primary hover:bg-background'
                      : 'hover:bg-background/50 text-muted-foreground hover:text-foreground'
                  }`}
                >
                  <link.icon className="w-4 h-4" />
                  {link.label}
                </Button>
              </Link>
            ))}
          </div>

          {/* Desktop Actions */}
          <div className="hidden md:flex items-center gap-3">
            <ThemeToggle />

            <Link href="/tasks/new">
              <Button
                size="sm"
                className="gap-2 h-10 px-5 gradient-primary text-white border-0 rounded-xl shadow-lg shadow-primary/20 hover:shadow-primary/40 hover:opacity-95 transition-all duration-300 btn-glow"
              >
                <Plus className="w-4 h-4" />
                New Task
              </Button>
            </Link>

            <Button
              variant="ghost"
              size="sm"
              onClick={handleLogout}
              className="h-10 w-10 p-0 rounded-xl text-muted-foreground hover:text-foreground hover:bg-muted transition-all"
              title="Logout"
            >
              <LogOut className="w-4 h-4" />
            </Button>
          </div>

          {/* Mobile Menu Button */}
          <div className="flex md:hidden items-center gap-2">
            <ThemeToggle />
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="h-10 w-10 p-0 rounded-xl"
            >
              {mobileMenuOpen ? (
                <X className="w-5 h-5" />
              ) : (
                <Menu className="w-5 h-5" />
              )}
            </Button>
          </div>
        </nav>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="md:hidden py-4 border-t border-border/40 animate-fade-in-down">
            <div className="flex flex-col gap-2">
              {navLinks.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setMobileMenuOpen(false)}
                >
                  <Button
                    variant="ghost"
                    className={`w-full justify-start gap-3 h-12 rounded-xl ${
                      isActive(link.href)
                        ? 'bg-primary/10 text-primary'
                        : 'text-muted-foreground'
                    }`}
                  >
                    <link.icon className="w-5 h-5" />
                    {link.label}
                  </Button>
                </Link>
              ))}

              <div className="border-t border-border/40 my-2" />

              <Link
                href="/tasks/new"
                onClick={() => setMobileMenuOpen(false)}
              >
                <Button className="w-full gap-2 h-12 gradient-primary text-white border-0 rounded-xl shadow-lg shadow-primary/20">
                  <Plus className="w-5 h-5" />
                  New Task
                </Button>
              </Link>

              <Button
                variant="ghost"
                onClick={handleLogout}
                className="w-full justify-start gap-3 h-12 rounded-xl text-muted-foreground hover:text-destructive"
              >
                <LogOut className="w-5 h-5" />
                Sign Out
              </Button>
            </div>
          </div>
        )}
      </div>
    </header>
  );
}

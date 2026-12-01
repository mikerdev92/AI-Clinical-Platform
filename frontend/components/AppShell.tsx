"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect } from "react";

import { useAuth } from "@/lib/auth";

const links = [
  { href: "/patients", label: "Patients" },
  { href: "/import-export", label: "Import / Export" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, loading, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const isLogin = pathname === "/login";

  useEffect(() => {
    if (!loading && !user && !isLogin) {
      router.replace("/login");
    }
    if (!loading && user && isLogin) {
      router.replace("/patients");
    }
  }, [loading, user, isLogin, router]);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center text-muted">
        Loading…
      </div>
    );
  }

  if (isLogin) {
    return <>{children}</>;
  }

  if (!user) {
    return null;
  }

  return (
    <div className="mx-auto flex min-h-screen w-full max-w-6xl flex-col px-4 py-6">
      <header className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border pb-4">
        <div>
          <p className="font-[family-name:var(--font-display)] text-2xl font-semibold tracking-tight text-accent">
            AI Clinical
          </p>
          <p className="text-sm text-muted">Phase 1 · Healthcare data entry</p>
        </div>
        <nav className="flex flex-wrap items-center gap-3">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`rounded-md px-3 py-1.5 text-sm font-semibold ${
                pathname.startsWith(link.href)
                  ? "bg-accent-soft text-accent"
                  : "text-muted hover:text-foreground"
              }`}
            >
              {link.label}
            </Link>
          ))}
          <span className="text-sm text-muted">
            {user.full_name} · {user.role}
          </span>
          <button type="button" className="btn btn-secondary" onClick={logout}>
            Log out
          </button>
        </nav>
      </header>
      <main className="flex-1">{children}</main>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearSession, useCurrentUser } from "@/lib/auth";
import { roleTitle } from "@/lib/roles";
import {
  IconBook,
  IconClipboardList,
  IconFolder,
  IconGrid,
  IconLogout,
  IconMenu,
  IconSearch,
  IconSettings,
  IconShield,
  IconSparkles,
} from "@/components/icons";

type NavItem = { href: string; label: string; icon: JSX.Element; roles?: string[] };

const NAV: NavItem[] = [
  { href: "/dashboard", label: "Dashboard", icon: <IconGrid /> },
  { href: "/search", label: "Search", icon: <IconSearch /> },
  { href: "/matters", label: "Matters", icon: <IconFolder /> },
  { href: "/research", label: "Research", icon: <IconBook /> },
  { href: "/predictive", label: "Predictive Modelling", icon: <IconSparkles /> },
  {
    href: "/admin",
    label: "Governance",
    icon: <IconShield />,
    roles: ["partner", "admin"],
  },
  {
    href: "/logs",
    label: "Logs",
    icon: <IconClipboardList />,
    roles: ["partner", "admin"],
  },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user } = useCurrentUser();
  const [open, setOpen] = useState(false);

  // Close the mobile drawer whenever the route changes.
  useEffect(() => {
    setOpen(false);
  }, [pathname]);

  const items = NAV.filter((i) => !i.roles || (user && i.roles.includes(user.role)));
  const initials = (user?.full_name ?? "?")
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
  const settingsActive = pathname === "/settings" || pathname?.startsWith("/settings/");

  function logout() {
    clearSession();
    router.push("/login");
  }

  const panel = (
    <div className="flex h-full flex-col bg-sidebar">
      {/* Brand */}
      <div className="px-5 py-5">
        <div className="text-sm font-semibold text-fg">CounselOS</div>
        <div className="text-[11px] text-faint">RooHarbour Property Law</div>
      </div>

      {/* Nav */}
      <nav className="flex-1 space-y-1 px-3">
        <p className="px-3 pb-1 pt-3 text-[10px] font-semibold uppercase tracking-wider text-faint">
          Workspace
        </p>
        {items.map((item) => {
          const active =
            pathname === item.href || pathname?.startsWith(item.href + "/");
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm transition ${
                active
                  ? "bg-accent text-accent-fg font-medium shadow-sm"
                  : "text-muted hover:bg-surface-2 hover:text-fg"
              }`}
            >
              <span className={active ? "text-accent-fg" : "text-faint"}>
                {item.icon}
              </span>
              {item.label}
            </Link>
          );
        })}
      </nav>

      {/* Settings + user footer */}
      <div className="space-y-1 border-t border-border p-3">
        <Link
          href="/settings"
          className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm transition ${
            settingsActive
              ? "bg-accent text-accent-fg font-medium shadow-sm"
              : "text-muted hover:bg-surface-2 hover:text-fg"
          }`}
        >
          <span className={settingsActive ? "text-accent-fg" : "text-faint"}>
            <IconSettings />
          </span>
          Settings
        </Link>
        {user && (
          <div className="mt-2 flex items-center gap-3 rounded-md bg-surface-2 p-2.5">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-accent/15 text-xs font-semibold text-accent">
              {initials}
            </span>
            <div className="min-w-0 flex-1 leading-tight">
              <div className="truncate text-sm font-medium text-fg">
                {user.full_name}
              </div>
              <div className="truncate text-xs text-muted">
                {roleTitle(user.role)}
              </div>
            </div>
            <button
              onClick={logout}
              title="Sign out"
              className="text-faint transition hover:text-fg"
            >
              <IconLogout />
            </button>
          </div>
        )}
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile top bar */}
      <div className="flex items-center justify-between border-b border-border bg-sidebar px-4 py-3 lg:hidden">
        <span className="text-sm font-semibold text-fg">CounselOS</span>
        <button
          onClick={() => setOpen(true)}
          aria-label="Open menu"
          className="rounded-md border border-border p-2 text-muted"
        >
          <IconMenu />
        </button>
      </div>

      {/* Desktop fixed sidebar */}
      <aside className="hidden w-64 shrink-0 border-r border-border lg:block">
        <div className="sticky top-0 h-screen">{panel}</div>
      </aside>

      {/* Mobile slide-over */}
      {open && (
        <div className="fixed inset-0 z-40 lg:hidden">
          <div
            className="absolute inset-0 bg-black/40"
            onClick={() => setOpen(false)}
          />
          <div className="absolute left-0 top-0 h-full w-64 border-r border-border shadow-xl">
            {panel}
          </div>
        </div>
      )}
    </>
  );
}

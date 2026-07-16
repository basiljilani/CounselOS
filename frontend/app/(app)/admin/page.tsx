"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import { useCurrentUser } from "@/lib/auth";
import { roleTitle } from "@/lib/roles";
import Badge from "@/components/Badge";
import type { Role, User } from "@/types";

export default function GovernancePage() {
  const { user } = useCurrentUser();
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState<string | null>(null);

  const isAdmin = user?.role === "admin";

  const loadUsers = useCallback(async () => {
    if (!isAdmin) return;
    try {
      const list = await api.get<User[]>("/api/users");
      setUsers(list);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not load users");
    }
  }, [isAdmin]);

  useEffect(() => {
    loadUsers();
  }, [loadUsers]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-fg">Governance</h1>
          <p className="mt-1 text-sm text-muted">Team &amp; role management.</p>
        </div>
        <Link
          href="/logs"
          className="text-sm font-medium text-accent hover:underline"
        >
          View the audit trail in Logs →
        </Link>
      </div>

      {error && <p className="text-sm text-rose-600 dark:text-rose-400">{error}</p>}

      {isAdmin && (
        <section className="space-y-4">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-faint">
            Team &amp; roles
          </h2>
          <AddUserForm onCreated={loadUsers} />
          <div className="overflow-hidden rounded-md border border-border bg-surface shadow-card">
            <table className="w-full text-sm">
              <thead className="bg-surface-2 text-left text-xs uppercase text-faint">
                <tr>
                  <th className="px-4 py-2.5">Name</th>
                  <th className="px-4 py-2.5">Email</th>
                  <th className="px-4 py-2.5">Title</th>
                  <th className="px-4 py-2.5">Status</th>
                  <th className="px-4 py-2.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <UserRow
                    key={u.id}
                    u={u}
                    isSelf={u.id === user?.id}
                    onChange={loadUsers}
                  />
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}

function UserRow({
  u,
  isSelf,
  onChange,
}: {
  u: User;
  isSelf: boolean;
  onChange: () => Promise<void>;
}) {
  const [busy, setBusy] = useState(false);

  async function toggle() {
    setBusy(true);
    try {
      await api.post(`/api/users/${u.id}/status`, { is_active: !u.is_active });
      await onChange();
    } finally {
      setBusy(false);
    }
  }

  return (
    <tr className="border-t border-border">
      <td className="px-4 py-2.5 text-fg">{u.full_name}</td>
      <td className="px-4 py-2.5 text-muted">{u.email}</td>
      <td className="px-4 py-2.5 text-muted">{roleTitle(u.role)}</td>
      <td className="px-4 py-2.5">
        {u.is_active ? (
          <Badge tone="positive">active</Badge>
        ) : (
          <Badge tone="danger">departed</Badge>
        )}
      </td>
      <td className="px-4 py-2.5 text-right">
        {isSelf ? (
          <span className="text-xs text-faint">you</span>
        ) : (
          <button
            onClick={toggle}
            disabled={busy}
            className="rounded-md border border-border px-2.5 py-1 text-xs text-muted transition hover:text-fg disabled:opacity-50"
          >
            {u.is_active ? "Deactivate" : "Reactivate"}
          </button>
        )}
      </td>
    </tr>
  );
}

function AddUserForm({ onCreated }: { onCreated: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [role, setRole] = useState<Role>("associate");
  const [password, setPassword] = useState("password123");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await api.post("/api/users", {
        email,
        full_name: name,
        role,
        password,
      });
      setEmail("");
      setName("");
      setRole("associate");
      setPassword("password123");
      setOpen(false);
      await onCreated();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not create user");
    } finally {
      setBusy(false);
    }
  }

  if (!open) {
    return (
      <button
        onClick={() => setOpen(true)}
        className="rounded-md bg-accent px-3 py-2 text-sm font-medium text-accent-fg transition hover:opacity-90"
      >
        + Add user
      </button>
    );
  }

  const inputCls =
    "rounded-md border border-border bg-surface px-3 py-2 text-sm text-fg focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20";

  return (
    <form
      onSubmit={submit}
      className="grid grid-cols-1 gap-3 rounded-md border border-border bg-surface p-4 shadow-card sm:grid-cols-2 lg:grid-cols-5"
    >
      <input className={inputCls} placeholder="Full name" value={name} onChange={(e) => setName(e.target.value)} required />
      <input className={inputCls} type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      <select className={inputCls} value={role} onChange={(e) => setRole(e.target.value as Role)}>
        <option value="associate">Associate</option>
        <option value="partner">Team Lawyer</option>
        <option value="admin">Partner</option>
      </select>
      <input className={inputCls} type="text" placeholder="Temp password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      <div className="flex gap-2">
        <button
          type="submit"
          disabled={busy}
          className="flex-1 rounded-md bg-accent px-3 py-2 text-sm font-medium text-accent-fg transition hover:opacity-90 disabled:opacity-50"
        >
          {busy ? "Adding…" : "Create"}
        </button>
        <button
          type="button"
          onClick={() => setOpen(false)}
          className="rounded-md border border-border px-3 py-2 text-sm text-muted transition hover:text-fg"
        >
          Cancel
        </button>
      </div>
      {error && <p className="text-sm text-rose-600 dark:text-rose-400 sm:col-span-2 lg:col-span-5">{error}</p>}
    </form>
  );
}

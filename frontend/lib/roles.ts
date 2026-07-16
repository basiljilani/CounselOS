import type { Role } from "@/types";

// The DB roles map to law-firm titles for the UI. Access semantics are
// unchanged — this is presentation only.
//   associate -> Associate      (sees only granted matters)
//   partner   -> Team Lawyer     (team + firm matters)
//   admin     -> Partner         (full firm-wide oversight)
const TITLE: Record<Role, string> = {
  associate: "Associate",
  partner: "Team Lawyer",
  admin: "Partner",
};

const SCOPE: Record<Role, string> = {
  associate: "Your matters",
  partner: "Team & firm",
  admin: "Firm-wide oversight",
};

const TAGLINE: Record<Role, string> = {
  associate: "Matters and documents you're cleared to work on.",
  partner: "Your team's matters plus firm activity and search insight.",
  admin: "Every matter, document, search, and audit event across the firm.",
};

export function roleTitle(role: Role): string {
  return TITLE[role] ?? role;
}

export function roleScope(role: Role): string {
  return SCOPE[role] ?? "";
}

export function roleTagline(role: Role): string {
  return TAGLINE[role] ?? "";
}

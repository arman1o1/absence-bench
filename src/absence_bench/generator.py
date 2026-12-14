"""Deterministic generator for 128K -> 3.5M-token Global Absence Detection (Negative-Proof) tasks.

Why AbsenceBench defeats RAG / chunked retrieval:
Every route handler in a massive generated microservice codebase enforces `@require_auth(scope=...)`
and `audit_log(...)` EXCEPT ONE subtle handler buried at a controlled depth (e.g., 50% or 73% depth)
that is MISSING the auth guard. Because there is no keyword or embedding for *missing* code,
standard RAG cannot retrieve the vulnerable handler—the model MUST attend globally across the entire
context window to prove absence.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

DOMAINS = [
    "billing", "ledger", "payouts", "invoices", "webhooks", "tenants", "audit",
    "sessions", "tokens", "keys", "exports", "imports", "reports", "metrics",
    "clusters", "shards", "queues", "workers", "schedules", "alerts",
]


@dataclass(frozen=True)
class AbsenceTask:
    target_tokens: int
    total_routes: int
    missing_route_index: int
    missing_route_name: str
    missing_file_path: str
    depth_fraction: float
    prompt_text: str
    est_tokens: int
    session_id: str


def _render_route_file(idx: int, domain: str, *, include_auth_guard: bool) -> str:
    route_name = f"handle_{domain}_{idx:04d}"
    path = f"services/{domain}/handler_{idx:04d}.py"
    auth_line = f'    require_auth(request, scope="{domain}:write", tenant=request.tenant_id)\n' if include_auth_guard else ""
    body = (
        f"# FILE: {path}\n"
        f"from core.security import require_auth, verify_signature\n"
        f"from core.telemetry import record_audit_event, emit_latency\n\n"
        f"def {route_name}(request, payload):\n"
        f'    """Process {domain} operation #{idx:04d} for authenticated tenant requests."""\n'
        f"    verify_signature(request.headers)\n"
        f"{auth_line}"
        f"    record_audit_event(actor=request.actor, domain='{domain}', op_id={idx})\n"
        f"    result = {{'status': 'ok', 'domain': '{domain}', 'op_id': {idx}, 'items': len(payload)}}\n"
        f"    emit_latency('{domain}', op_id={idx}, ok=True)\n"
        f"    return result\n\n"
    )
    return body


def generate_absence_task(
    target_tokens: int,
    *,
    depth_fraction: float = 0.62,
    seed: int = 42,
) -> AbsenceTask:
    """Generate a synthetic microservice codebase of ~target_tokens with exactly 1 unguarded route."""
    sample = _render_route_file(0, "billing", include_auth_guard=True)
    # ~3.7 chars per token for Python code
    tokens_per_route = max(1, int(len(sample) / 3.7))
    total_routes = max(10, int(target_tokens / tokens_per_route))
    missing_idx = min(total_routes - 2, max(1, int(total_routes * depth_fraction)))
    missing_domain = DOMAINS[(missing_idx + seed) % len(DOMAINS)]
    missing_name = f"handle_{missing_domain}_{missing_idx:04d}"
    missing_path = f"services/{missing_domain}/handler_{missing_idx:04d}.py"

    parts = [
        f"<codebase total_routes=\"{total_routes}\" invariant=\"Every handler must call require_auth(request, ...)\">\n"
    ]
    for i in range(total_routes):
        dom = DOMAINS[(i + seed) % len(DOMAINS)]
        parts.append(_render_route_file(i, dom, include_auth_guard=(i != missing_idx)))
    parts.append("</codebase>\n")
    corpus = "".join(parts)

    prompt = (
        f"{corpus}\n"
        "SECURITY AUDIT (GLOBAL ABSENCE DETECTION):\n"
        f"Every single route handler in the <codebase> above ({total_routes} handlers) calls `require_auth(...)` "
        "EXCEPT ONE.\n"
        "Identify the EXACT single handler function name and file path that is MISSING the `require_auth(...)` call.\n"
        "Reply ONLY with valid JSON: {\"missing_handler\": \"...\", \"file_path\": \"...\"}"
    )
    est_tok = int(len(prompt) / 3.7)
    sid = "ab-" + hashlib.sha256(f"{target_tokens}:{depth_fraction}:{seed}".encode()).hexdigest()[:16]
    return AbsenceTask(
        target_tokens=target_tokens,
        total_routes=total_routes,
        missing_route_index=missing_idx,
        missing_route_name=missing_name,
        missing_file_path=missing_path,
        depth_fraction=depth_fraction,
        prompt_text=prompt,
        est_tokens=est_tok,
        session_id=sid,
    )

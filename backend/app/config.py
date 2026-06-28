"""Central configuration for the ThatContract backend.

All values can be overridden via environment variables (see .env.example).
This module also holds the contract-type -> expected-clause maps used to
compute "missing clauses", and shared constants such as the legal disclaimer.
"""
from __future__ import annotations

import os
from pathlib import Path

# Load a .env file if present (best-effort; python-dotenv is a uvicorn dep).
try:  # pragma: no cover - trivial
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except Exception:  # pragma: no cover
    pass


def _env(key: str, default: str) -> str:
    return os.environ.get(key, default)


def _env_bool(key: str, default: bool = False) -> bool:
    raw = os.environ.get(key)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


# --- Ollama ---------------------------------------------------------------
OLLAMA_HOST: str = _env("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
DEFAULT_MODEL: str = _env("THATCONTRACT_MODEL", "llama3.2")
OLLAMA_TIMEOUT_S: float = float(_env("THATCONTRACT_OLLAMA_TIMEOUT", "180"))

# Preference ordering used when auto-detecting the "best" installed model.
# Earlier == preferred. Matching is by substring against the installed tag.
MODEL_PREFERENCE: list[str] = [
    "llama3.2",
    "llama3.1",
    "llama3",
    "qwen2.5",
    "qwen2",
    "mistral",
    "gemma2",
    "gemma",
    "phi3",
    "phi",
    "llama2",
]

# --- Server ---------------------------------------------------------------
HOST: str = _env("THATCONTRACT_HOST", "0.0.0.0")
PORT: int = int(_env("THATCONTRACT_PORT", "8000"))
FRONTEND_ORIGIN: str = _env("THATCONTRACT_FRONTEND_ORIGIN", "http://localhost:3000")

# Allow disabling AI entirely (deterministic-only). Pipeline still produces a
# full, valid ContractReport.
DISABLE_AI: bool = _env_bool("THATCONTRACT_DISABLE_AI", False)

# --- Paths ----------------------------------------------------------------
BACKEND_DIR: Path = Path(__file__).resolve().parent.parent
_default_data = BACKEND_DIR.parent / "data"
DATA_DIR: Path = Path(_env("THATCONTRACT_DATA_DIR", str(_default_data))).resolve()
DB_PATH: Path = DATA_DIR / "thatcontract.db"

DEMO_DIR: Path = BACKEND_DIR.parent / "demo"

# JSON file sub-directories under DATA_DIR.
SUBDIRS = ("contracts", "analysis", "ocr", "reports", "comparisons", "chat")


def ensure_dirs() -> None:
    """Create the data directory tree if it does not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for sub in SUBDIRS:
        (DATA_DIR / sub).mkdir(parents=True, exist_ok=True)


# --- Reading speed --------------------------------------------------------
WORDS_PER_MINUTE: int = 200

# --- Disclaimer -----------------------------------------------------------
DISCLAIMER: str = (
    "ThatContract is not a lawyer and does not provide legal advice. This is an "
    "automated, plain-English overview to help you understand your document. For "
    "decisions that matter, please consult a qualified legal professional."
)

# --- Health thresholds ----------------------------------------------------
# Number of "attention" findings that tips the overall health.
HEALTH_HIGH_RISK_ATTENTION = 3
HEALTH_ATTENTION_REVIEW = 2

# --- Contract types & their expected clause categories --------------------
# Used to compute `missingClauses`. Keys are detected contract types; values are
# (category, friendly label, why-expected) tuples.
CONTRACT_TYPES: list[str] = [
    "Employment Contract",
    "Non-Disclosure Agreement",
    "Rental Agreement",
    "Lease Agreement",
    "Freelance Agreement",
    "Service Agreement",
    "Consulting Agreement",
    "Sales Contract",
    "Partnership Agreement",
    "Loan Agreement",
    "Terms of Service",
    "Privacy Policy",
    "General Contract",
]

EXPECTED_CLAUSES: dict[str, list[tuple[str, str, str]]] = {
    "Employment Contract": [
        ("Salary", "Compensation", "An employment contract should clearly state pay and how it is calculated."),
        ("Termination", "Termination", "Both sides should know how and when the relationship can end."),
        ("Notice Period", "Notice Period", "Defines how much warning either party must give before leaving."),
        ("Confidentiality", "Confidentiality", "Protects sensitive company information you may handle."),
        ("Intellectual Property", "Intellectual Property / Work Ownership", "Clarifies who owns the work you create."),
        ("Jurisdiction", "Governing Law / Jurisdiction", "Sets which courts and laws apply if there is a dispute."),
    ],
    "Non-Disclosure Agreement": [
        ("Confidentiality", "Confidentiality / Scope", "The core promise of an NDA — what is secret."),
        ("Termination", "Term / Duration", "How long the confidentiality obligation lasts."),
        ("Jurisdiction", "Governing Law / Jurisdiction", "Which courts decide a breach."),
        ("Penalty", "Remedies / Damages", "What happens if confidential information leaks."),
    ],
    "Rental Agreement": [
        ("Deposit", "Security Deposit", "States the deposit amount and how it is returned."),
        ("Payment", "Rent", "The rent amount, due date and payment method."),
        ("Termination", "Termination / Vacating", "How the tenancy can be ended by either side."),
        ("Notice Period", "Notice Period", "How much notice is needed before moving out."),
        ("Maintenance", "Maintenance / Repairs", "Who is responsible for upkeep and repairs."),
        ("Jurisdiction", "Governing Law / Jurisdiction", "Which local laws and courts apply."),
    ],
    "Lease Agreement": [
        ("Deposit", "Security Deposit", "States the deposit amount and how it is returned."),
        ("Payment", "Rent / Lease Payment", "The amount, due date and payment method."),
        ("Termination", "Termination / Lock-in", "How the lease can be ended and any lock-in."),
        ("Maintenance", "Maintenance / Repairs", "Who is responsible for upkeep and repairs."),
        ("Renewal", "Renewal", "Whether and how the lease renews."),
    ],
    "Freelance Agreement": [
        ("Payment", "Payment Terms", "How and when the freelancer is paid."),
        ("Deliverables", "Scope / Deliverables", "What exactly is being delivered."),
        ("Intellectual Property", "IP / Ownership of Work", "Who owns the delivered work."),
        ("Termination", "Termination", "How either side can end the engagement."),
        ("Confidentiality", "Confidentiality", "Protects each side's private information."),
        ("Liability", "Liability", "Limits on responsibility if something goes wrong."),
    ],
    "Service Agreement": [
        ("Payment", "Fees / Payment", "How and when fees are paid."),
        ("Deliverables", "Scope of Services", "What services are provided."),
        ("Termination", "Termination", "How the agreement can end."),
        ("Liability", "Liability", "Caps on responsibility for damages."),
        ("Warranty", "Warranties", "Promises about quality of the service."),
        ("Jurisdiction", "Governing Law", "Which laws govern the agreement."),
    ],
    "Consulting Agreement": [
        ("Payment", "Fees / Payment", "How the consultant is paid."),
        ("Deliverables", "Scope / Deliverables", "What the consultant will deliver."),
        ("Confidentiality", "Confidentiality", "Protects the client's information."),
        ("Intellectual Property", "IP / Ownership", "Who owns the work product."),
        ("Termination", "Termination", "How the engagement ends."),
    ],
    "Sales Contract": [
        ("Payment", "Price / Payment", "The price and payment schedule."),
        ("Deliverables", "Goods / Delivery", "What is sold and delivery terms."),
        ("Warranty", "Warranty", "Promises about the goods."),
        ("Refund", "Refund / Returns", "Whether returns or refunds are allowed."),
        ("Liability", "Liability", "Limits on responsibility for defects."),
    ],
    "Partnership Agreement": [
        ("Payment", "Capital / Profit Sharing", "How money and profits are shared."),
        ("Termination", "Dissolution / Exit", "How a partner can exit or the partnership ends."),
        ("Liability", "Liability", "How liabilities are shared."),
        ("Jurisdiction", "Governing Law", "Which laws govern the partnership."),
    ],
    "Loan Agreement": [
        ("Payment", "Repayment Terms", "How and when the loan is repaid."),
        ("Penalty", "Default / Penalty", "What happens on late or missed payment."),
        ("Jurisdiction", "Governing Law", "Which laws govern the loan."),
    ],
    "Terms of Service": [
        ("Termination", "Termination / Suspension", "How accounts can be terminated."),
        ("Liability", "Limitation of Liability", "Limits on the provider's responsibility."),
        ("Privacy", "Privacy / Data", "How user data is handled."),
        ("Jurisdiction", "Governing Law", "Which laws govern the terms."),
        ("Arbitration", "Dispute Resolution", "How disputes are resolved."),
    ],
    "Privacy Policy": [
        ("Privacy", "Data Collection", "What data is collected."),
        ("Privacy", "Data Use", "How collected data is used."),
        ("Jurisdiction", "Governing Law", "Which laws govern the policy."),
    ],
    "General Contract": [
        ("Termination", "Termination", "How the agreement can end."),
        ("Liability", "Liability", "Limits on responsibility."),
        ("Jurisdiction", "Governing Law", "Which laws apply."),
    ],
}

# Dimensions used by the comparison engine (category -> friendly dimension).
COMPARISON_DIMENSIONS: list[tuple[str, str]] = [
    ("Salary", "Compensation / Salary"),
    ("Payment", "Payment Terms"),
    ("Deposit", "Deposit"),
    ("Termination", "Termination"),
    ("Notice Period", "Notice Period"),
    ("Confidentiality", "Confidentiality"),
    ("Non-compete", "Non-compete"),
    ("Intellectual Property", "Intellectual Property"),
    ("Liability", "Liability"),
    ("Indemnity", "Indemnity"),
    ("Penalty", "Penalty"),
    ("Renewal", "Renewal"),
    ("Auto Renewal", "Auto Renewal"),
    ("Jurisdiction", "Jurisdiction"),
    ("Arbitration", "Arbitration"),
]

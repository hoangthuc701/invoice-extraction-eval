"""Data shapes shared by extraction, validation, review and evaluation.

Every scalar the model returns carries its value exactly as printed (so a reviewer
can find it on the page) and the model's confidence; validation adds flags.
"""
from __future__ import annotations

import os
from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low"]

# Header and totals fields, in the order they are shown and scored.
HEADER_FIELDS = [
    "invoice_no",
    "invoice_date",
    "seller",
    "client",
    "seller_tax_id",
    "client_tax_id",
    "iban",
]
TOTAL_FIELDS = ["total_net", "total_vat", "total_gross"]
ITEM_FIELDS = ["description", "qty", "net_price", "net_worth", "vat_rate", "gross_worth"]

# Fields that must be present for a document to pass without review.
REQUIRED_FIELDS = ["invoice_no", "invoice_date", "seller", "total_gross"]

# Fields where a misread costs money or breaks matching: amounts, IDs, dates, IBAN.
# Names, addresses and item descriptions are free text.
CRITICAL_FIELDS = {"invoice_no", "invoice_date", "seller_tax_id", "client_tax_id", "iban",
                   "total_net", "total_vat", "total_gross",
                   "qty", "net_price", "net_worth", "vat_rate", "gross_worth"}

# REVIEW_POLICY decides which flags hold a document for a person:
#   all      - any flag (default, safest)
#   critical - every failed rule, but the model's own doubt only on critical fields;
#              doubtful free text (names, descriptions) is highlighted, not held.
REVIEW_POLICIES = ("all", "critical")


def is_critical(path: str) -> bool:
    return path.rsplit(".", 1)[-1] in CRITICAL_FIELDS


def review_policy() -> str:
    policy = os.getenv("REVIEW_POLICY", "all").strip().lower() or "all"
    if policy not in REVIEW_POLICIES:
        raise ValueError(f"REVIEW_POLICY must be one of {REVIEW_POLICIES}, got {policy!r}")
    return policy


class ExtractedField(BaseModel):
    value: str | None = Field(default=None, description="Verbatim as printed; None if absent")
    confidence: Confidence = "low"
    flags: list[str] = Field(default_factory=list, description="Why this field needs review")

    @property
    def needs_review(self) -> bool:
        return bool(self.flags)


class LineItem(BaseModel):
    description: ExtractedField = Field(default_factory=ExtractedField)
    qty: ExtractedField = Field(default_factory=ExtractedField)
    net_price: ExtractedField = Field(default_factory=ExtractedField)
    net_worth: ExtractedField = Field(default_factory=ExtractedField)
    vat_rate: ExtractedField = Field(default_factory=ExtractedField)
    gross_worth: ExtractedField = Field(default_factory=ExtractedField)


class Invoice(BaseModel):
    invoice_no: ExtractedField = Field(default_factory=ExtractedField)
    invoice_date: ExtractedField = Field(default_factory=ExtractedField)
    seller: ExtractedField = Field(default_factory=ExtractedField)
    client: ExtractedField = Field(default_factory=ExtractedField)
    seller_tax_id: ExtractedField = Field(default_factory=ExtractedField)
    client_tax_id: ExtractedField = Field(default_factory=ExtractedField)
    iban: ExtractedField = Field(default_factory=ExtractedField)
    items: list[LineItem] = Field(default_factory=list)
    total_net: ExtractedField = Field(default_factory=ExtractedField)
    total_vat: ExtractedField = Field(default_factory=ExtractedField)
    total_gross: ExtractedField = Field(default_factory=ExtractedField)
    # Problems that belong to the whole document, e.g. "duplicate of inv-0012".
    doc_flags: list[str] = Field(default_factory=list)

    def scalar_fields(self) -> dict[str, ExtractedField]:
        return {name: getattr(self, name) for name in HEADER_FIELDS + TOTAL_FIELDS}

    def all_fields(self):
        """Yield (path, field) for every field, items included, e.g. ('items.2.qty', f)."""
        yield from self.scalar_fields().items()
        for i, item in enumerate(self.items):
            for name in ITEM_FIELDS:
                yield f"items.{i}.{name}", getattr(item, name)

    def flagged_paths(self) -> list[str]:
        return [path for path, f in self.all_fields() if f.needs_review]

    def blocking_paths(self, policy: str | None = None) -> list[str]:
        """Flagged fields that stop the document from being auto-approved under the policy."""
        policy = policy or review_policy()
        if policy == "all":
            return self.flagged_paths()
        return [path for path, f in self.all_fields()
                if f.needs_review and (is_critical(path) or any(not r.startswith("model confidence") for r in f.flags))]

    def held_for_review(self, policy: str | None = None) -> bool:
        return bool(self.doc_flags) or bool(self.blocking_paths(policy))

    @property
    def needs_review(self) -> bool:
        return self.held_for_review()


class ExtractionRun(BaseModel):
    """One model call on one document, with what it cost."""

    doc_id: str
    model: str
    invoice: Invoice | None
    error: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    latency_s: float = 0.0
    route: str = ""  # "text-layer" or "vision"

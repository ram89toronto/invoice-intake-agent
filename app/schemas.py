from pydantic import BaseModel, Field


class EmailWorkflowContext(BaseModel):
    subject: str | None = None
    sender_name: str | None = None
    sender_email: str | None = None
    po_number_expected: str | None = None
    payment_terms_expected: str | None = None
    project_name: str | None = None
    cost_centres_expected: list[str] = Field(default_factory=list)
    provinces_expected: list[str] = Field(default_factory=list)
    reply_all_supported: bool = False
    can_request_approval_email: bool = False
    can_request_po_summary: bool = False
    can_request_receiving_confirmation: bool = False
    duplicate_warning_present: bool = False
    body_excerpt: str | None = None


class LineItem(BaseModel):
    line_no: int | None = None
    sku: str | None = None
    description: str | None = None
    quantity: float | None = None
    unit_price: float | None = None
    line_total: float | None = None


class TaxRow(BaseModel):
    jurisdiction: str | None = None
    taxable_amount: float | None = None
    tax_type: str | None = None
    tax_amount: float | None = None


class SiteAllocationRow(BaseModel):
    site_name: str | None = None
    province: str | None = None
    cost_centre: str | None = None
    delivery_window: str | None = None
    notes: str | None = None


class InvoiceData(BaseModel):
    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: str | None = None
    due_date: str | None = None
    payment_terms: str | None = None
    po_number: str | None = None
    project_name: str | None = None
    currency: str | None = None

    subtotal: float | None = None
    total_tax: float | None = None
    total_due: float | None = None

    cost_centres: list[str] = Field(default_factory=list)
    provinces: list[str] = Field(default_factory=list)

    line_items: list[LineItem] = Field(default_factory=list)
    tax_summary: list[TaxRow] = Field(default_factory=list)
    site_allocations: list[SiteAllocationRow] = Field(default_factory=list)

    notes: list[str] = Field(default_factory=list)

class PlannerDecision(BaseModel):
    action: str
    reason: str
    issues: list[str] = Field(default_factory=list)

class FinalOutput(BaseModel):
    status: str
    message_subject: str
    message_body: str
    invoice_data: InvoiceData
    planner_decision: PlannerDecision

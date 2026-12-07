"""Database schema context builder for Text-to-SQL prompts."""

from config import config


SQLITE_SCHEMA_CONTEXT = """
Database Dialect: SQLite
Table: synthetic_claims (1,000 synthetic healthcare claims rows)

Columns:
- claim_id (TEXT, PRIMARY KEY): Unique claim identifier (e.g., '0HO1FSN4AP')
- provider_id (TEXT): 10-digit healthcare provider identifier
- patient_id (TEXT): 10-digit synthetic patient identifier
- date_of_service (TEXT): ISO date 'YYYY-MM-DD' (range: '2024-05-01' to '2024-09-20')
- billed_amount (REAL): Total amount billed by the provider in USD
- procedure_code (TEXT): CPT/HCPCS procedure code (e.g., '99231', '99213')
- diagnosis_code (TEXT): ICD-10 diagnosis code (e.g., 'A02.1', 'A16.5')
- allowed_amount (REAL): Insurance allowed amount in USD
- paid_amount (REAL): Actual amount paid in USD
- insurance_type (TEXT): Payer category. Exact values: 'Commercial', 'Medicaid', 'Medicare', 'Self-Pay'
- claim_status (TEXT): Processing status. Exact values: 'Denied', 'Paid', 'Under Review'
- reason_code (TEXT): Denial or adjustment reason text (e.g., 'Incorrect billing information', 'Pre-existing condition')
- follow_up_required (TEXT): Exact values: 'Yes', 'No'
- ar_status (TEXT): Accounts receivable status. Exact values: 'Closed', 'Denied', 'On Hold', 'Open', 'Partially Paid', 'Pending'
- outcome (TEXT): Final claim outcome. Exact values: 'Denied', 'Paid', 'Partially Paid'
""".strip()


def get_schema_context() -> str:
    """Return the active database schema description for the LLM."""
    if config.database.backend.lower() == "sqlite":
        return SQLITE_SCHEMA_CONTEXT
    return SQLITE_SCHEMA_CONTEXT

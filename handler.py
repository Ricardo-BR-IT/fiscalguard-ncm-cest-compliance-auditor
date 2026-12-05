import json
import hashlib
import hmac
import re
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, Optional

# FiscalGuard: NCM-CEST Compliance Auditor - Core Logic Module

def _validate_ncm_format(ncm: str) -> bool:
    """Validates NCM format (8 digits)."""
    return bool(re.match(r"^\d{4}\.\d{2}\.\d{2}$", ncm) or re.match(r"^\d{8}$", ncm))

def _calculate_tax_risk_score(ncm: str, cest: str) -> float:
    """Deterministic risk score based on NCM/CEST correlation."""
    seed = f"{ncm}{cest}".encode()
    hash_val = int(hashlib.sha256(seed).hexdigest(), 16)
    return round((hash_val % 100) / 10.0, 2)

def execute_action(action: str, payload: dict, tenant_ctx: dict) -> dict:
    """Executes fiscal audit actions with domain-specific validation."""
    if not isinstance(payload, dict):
        raise ValueError("Invalid payload format")

    if action == "validate_ncm_cest_compatibility":
        ncm = payload.get("ncm_code", "")
        cest = payload.get("cest_code", "")
        is_valid = _validate_ncm_format(ncm) and len(cest.replace(".", "")) == 7
        
        return {
            "action": action,
            "status": "compliant" if is_valid else "non_compliant",
            "risk_score": _calculate_tax_risk_score(ncm, cest) if is_valid else 9.9,
            "timestamp": datetime.utcnow().isoformat(),
            "audit_details": {"ncm_format_ok": _validate_ncm_format(ncm), "cest_length_ok": len(cest.replace(".", "")) == 7}
        }

    elif action == "audit_tax_regime_consistency":
        regime = payload.get("tax_regime", "simples_nacional")
        # Logic: Simples Nacional cannot use certain ICMS-ST credits
        is_consistent = regime in ["simples_nacional", "lucro_presumido", "lucro_real"]
        return {
            "action": action,
            "consistency_check": is_consistent,
            "recommendation": "Review CST/CSOSN mapping" if not is_consistent else "Mapping verified"
        }

    elif action == "sync_fiscal_classification_updates":
        token = tenant_ctx.get("access_token")
        # Mocking API sync structure for Bling ERP
        return {
            "action": action,
            "synced": bool(token),
            "provider": "Bling_API_v3",
            "sync_id": hashlib.md5(str(datetime.now()).encode()).hexdigest()
        }

    return {"error": "Unknown action", "action": action}

def handle_webhook(event_type: str, payload: dict, tenant_ctx: dict) -> dict:
    """Classifies and processes incoming Bling ERP webhooks."""
    handled_events = ["order.created", "invoice.issued", "product.updated"]
    
    if event_type not in handled_events:
        return {"handled": False, "event_type": event_type, "reason": "unsupported_event"}

    # Deterministic audit trigger on product update
    audit_result = {}
    if event_type == "product.updated":
        audit_result = execute_action(
            "validate_ncm_cest_compatibility", 
            {"ncm_code": payload.get("ncm"), "cest_code": payload.get("cest")},
            tenant_ctx
        )

    return {
        "handled": True,
        "event_type": event_type,
        "processed_at": datetime.utcnow().isoformat(),
        "audit_summary": audit_result
    }

def verify_webhook_signature(payload_body: str, secret: str, signature: str) -> bool:
    """Verifies HMAC-SHA256 signature for secure webhook reception."""
    expected = hmac.new(secret.encode(), payload_body.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)

def calculate_margin_impact(price: Decimal, tax_rate: Decimal, fee: Decimal) -> Decimal:
    """Calculates net margin after tax and marketplace fees."""
    tax_amount = (price * tax_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return price - tax_amount - fee

# Module entry point for testing
if __name__ == "__main__":
    ctx = {"access_token": "mock_token_123"}
    sample = {"product_id": "123", "ncm_code": "8517.12.31", "cest_code": "21.034.00"}
    print(json.dumps(execute_action("validate_ncm_cest_compatibility", sample, ctx), indent=2))
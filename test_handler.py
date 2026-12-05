import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

def test_validate_ncm_cest_compatibility_success():
    """Test primary action with valid NCM/CEST format."""
    payload = {
        "ncm_code": "8517.12.31",
        "cest_code": "21.034.00"
    }
    ctx = {"access_token": "test_token"}
    result = execute_action("validate_ncm_cest_compatibility", payload, ctx)
    
    assert result["status"] == "compliant"
    assert isinstance(result["risk_score"], float)
    assert result["audit_details"]["ncm_format_ok"] is True
    assert result["audit_details"]["cest_length_ok"] is True
    assert "timestamp" in result

def test_audit_tax_regime_consistency_edge_cases():
    """Test regime consistency with valid and invalid inputs."""
    ctx = {}
    # Valid case
    res1 = execute_action("audit_tax_regime_consistency", {"tax_regime": "lucro_real"}, ctx)
    assert res1["consistency_check"] is True
    assert res1["recommendation"] == "Mapping verified"
    
    # Invalid case
    res2 = execute_action("audit_tax_regime_consistency", {"tax_regime": "unknown_regime"}, ctx)
    assert res2["consistency_check"] is False
    assert res2["recommendation"] == "Review CST/CSOSN mapping"

def test_sync_fiscal_classification_updates_auth():
    """Test sync action with and without tenant context."""
    # With token
    res_auth = execute_action("sync_fiscal_classification_updates", {}, {"access_token": "abc"})
    assert res_auth["synced"] is True
    assert res_auth["provider"] == "Bling_API_v3"
    
    # Without token
    res_no_auth = execute_action("sync_fiscal_classification_updates", {}, {})
    assert res_no_auth["synced"] is False

def test_handle_webhook_product_updated():
    """Test webhook handling for product updates."""
    payload = {"ncm": "1234.56.78", "cest": "1234567"}
    ctx = {"access_token": "token"}
    
    result = handle_webhook("product.updated", payload, ctx)
    
    assert result["handled"] is True
    assert result["event_type"] == "product.updated"
    assert result["audit_summary"]["action"] == "validate_ncm_cest_compatibility"
    assert result["audit_summary"]["status"] == "compliant"

def test_handle_webhook_unsupported_event():
    """Test resilience against unsupported webhook events."""
    result = handle_webhook("order.deleted", {}, {})
    assert result["handled"] is False
    assert result["reason"] == "unsupported_event"

def test_invalid_payload_resilience():
    """Test error handling for malformed inputs."""
    with pytest.raises(ValueError, match="Invalid payload format"):
        execute_action("validate_ncm_cest_compatibility", "not_a_dict", {})

    # Test unknown action
    result = execute_action("unknown_action", {}, {})
    assert result["error"] == "Unknown action"

def test_ncm_cest_boundary_conditions():
    """Test boundary conditions for NCM/CEST validation."""
    ctx = {}
    # Invalid NCM format
    res = execute_action("validate_ncm_cest_compatibility", {"ncm_code": "123", "cest_code": "1234567"}, ctx)
    assert res["status"] == "non_compliant"
    assert res["risk_score"] == 9.9
    
    # Invalid CEST length
    res2 = execute_action("validate_ncm_cest_compatibility", {"ncm_code": "1234.56.78", "cest_code": "123"}, ctx)
    assert res2["status"] == "non_compliant"
    assert res2["audit_details"]["cest_length_ok"] is False

def test_complex_payload_integration():
    """Test the specific complex payload requested."""
    payload = {
        "product_id": "123456789", 
        "ncm_code": "8517.12.31", 
        "cest_code": "21.034.00", 
        "origin_state": "SP", 
        "destination_state": "RJ", 
        "tax_regime": "simples_nacional", 
        "check_sefaz_status": True
    }
    # Extracting relevant parts for the specific action
    action_payload = {"ncm_code": payload["ncm_code"], "cest_code": payload["cest_code"]}
    result = execute_action("validate_ncm_cest_compatibility", action_payload, {})
    
    assert result["status"] == "compliant"
    assert isinstance(result["risk_score"], float)
from bigtool import BigtoolPicker
from mcp_client import MCPClient
import time
import random

bigtool = BigtoolPicker()
mcp = MCPClient()

def intake_node(state):
    storage_tool = bigtool.select("storage", ["s3", "gcs", "local_fs"])
    raw_id = f"RAW_{int(time.time())}"
    
    log = f"[INTAKE] Storage tool: {storage_tool}, raw_id: {raw_id}"
    return {"raw_id": raw_id, "logs": [log]}

def understand_node(state):
    ocr_tool = bigtool.select("ocr", ["google_vision", "tesseract", "aws_textract"])
    
    parsed_invoice = {
        "invoice_text": "Sample invoice text",
        "parsed_line_items": state["invoice_payload"].get("line_items", []),
        "detected_pos": ["PO-2024-123"],
        "currency": state["invoice_payload"].get("currency", "USD")
    }
    
    log = f"[UNDERSTAND] OCR tool: {ocr_tool}, line_items: {len(parsed_invoice['parsed_line_items'])}"
    return {"parsed_invoice": parsed_invoice, "logs": [log]}

def prepare_node(state):
    enrichment_tool = bigtool.select("enrichment", ["clearbit", "people_data_labs", "vendor_db"])
    
    vendor_profile = {
        "normalized_name": state["invoice_payload"]["vendor_name"],
        "tax_id": state["invoice_payload"].get("vendor_tax_id"),
        "risk_score": 0.15
    }
    
    log = f"[PREPARE] Enrichment tool: {enrichment_tool}, risk_score: {vendor_profile['risk_score']}"
    return {"vendor_profile": vendor_profile, "logs": [log]}

def retrieve_node(state):
    erp_tool = bigtool.select("erp_connector", ["sap_sandbox", "netsuite", "mock_erp"])
    
    matched_pos = [{"po_id": "PO-2024-123", "amount": 15000}]
    
    log = f"[RETRIEVE] ERP tool: {erp_tool}, matched_pos: {len(matched_pos)}"
    return {"matched_pos": matched_pos, "logs": [log]}

def match_two_way_node(state):
    match_score = random.uniform(0.75, 0.95)
    match_result = "MATCHED" if match_score >= 0.90 else "FAILED"
    
    log = f"[MATCH_TWO_WAY] match_score: {match_score:.2f}, result: {match_result}"
    return {"match_score": match_score, "match_result": match_result, "logs": [log]}

def checkpoint_hitl_node(state):
    if state.get("match_result") != "FAILED":
        return {"logs": ["[CHECKPOINT_HITL] Skipped - match passed"]}
    
    db_tool = bigtool.select("db", ["postgres", "sqlite", "dynamodb"])
    review_checkpoint_id = f"CHK_{int(time.time())}"
    
    log = f"[CHECKPOINT_HITL] DB tool: {db_tool}, checkpoint_id: {review_checkpoint_id}, PAUSED"
    return {"review_checkpoint_id": review_checkpoint_id, "logs": [log]}

def hitl_decision_node(state):
    decision = state.get("human_decision", "PENDING")
    log = f"[HITL_DECISION] Human decision: {decision}"
    return {"logs": [log]}

def reconcile_node(state):
    accounting_entries = [
        {"type": "debit", "amount": state["invoice_payload"]["amount"]},
        {"type": "credit", "amount": state["invoice_payload"]["amount"]}
    ]
    
    log = f"[RECONCILE] Entries created: {len(accounting_entries)}"
    return {"accounting_entries": accounting_entries, "logs": [log]}

def approve_node(state):
    approval_status = "AUTO_APPROVED"
    log = f"[APPROVE] Status: {approval_status}"
    return {"approval_status": approval_status, "logs": [log]}

def posting_node(state):
    erp_tool = bigtool.select("erp_connector", ["sap_sandbox", "netsuite", "mock_erp"])
    posted = True
    
    log = f"[POSTING] ERP tool: {erp_tool}, posted: {posted}"
    return {"posted": posted, "logs": [log]}

def notify_node(state):
    email_tool = bigtool.select("email", ["sendgrid", "smartlead", "ses"])
    
    log = f"[NOTIFY] Email tool: {email_tool}, notifications sent"
    return {"logs": [log]}

def complete_node(state):
    if state.get("human_decision") == "REJECT":
        final_payload = {
            "status": "REQUIRES_MANUAL_HANDLING",
            "invoice_id": state["invoice_payload"]["invoice_id"]
        }
    else:
        final_payload = {
            "status": "COMPLETED",
            "invoice_id": state["invoice_payload"]["invoice_id"],
            "amount": state["invoice_payload"]["amount"],
            "posted": state.get("posted", False)
        }
    
    log = f"[COMPLETE] Status: {final_payload['status']}"
    return {"final_payload": final_payload, "logs": [log]}
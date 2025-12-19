# 🤖 Langie - LangGraph Invoice Processing Agent

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2.55-green.svg)](https://github.com/langchain-ai/langgraph)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-red.svg)](https://flask.palletsprojects.com/)

An intelligent invoice processing workflow agent built with LangGraph, featuring Human-in-the-Loop (HITL) checkpoints, dynamic Bigtool selection, and MCP server integration.

## 🎯 Features

- **12-Stage Invoice Processing Pipeline** - Complete workflow from intake to completion
- **Human-in-the-Loop Checkpoints** - Automatic pause for human review when matching fails
- **Bigtool Dynamic Selection** - Runtime selection of OCR, enrichment, ERP, and database tools
- **MCP Integration** - Routes abilities to COMMON (internal) and ATLAS (external) servers
- **State Persistence** - LangGraph checkpoint system maintains state across stages
- **Real-time UI** - Beautiful web interface with stage progress tracking and execution logs
- **Conditional Routing** - Deterministic and non-deterministic workflow nodes

## 🏗️ Architecture
```
┌─────────────┐
│   INTAKE    │ → Validate & store invoice
└──────┬──────┘
       ↓
┌─────────────┐
│ UNDERSTAND  │ → OCR extraction (Bigtool: Tesseract/Vision/Textract)
└──────┬──────┘
       ↓
┌─────────────┐
│   PREPARE   │ → Vendor enrichment (Bigtool: Clearbit/PDL/VendorDB)
└──────┬──────┘
       ↓
┌─────────────┐
│  RETRIEVE   │ → Fetch PO/GRN (Bigtool: SAP/NetSuite/MockERP)
└──────┬──────┘
       ↓
┌─────────────┐
│MATCH_TWO_WAY│ → Compute match score
└──────┬──────┘
       ↓
   [Score < 0.90?]
       ↓ YES
┌─────────────┐
│CHECKPOINT   │ → Pause & store state
│   _HITL     │
└──────┬──────┘
       ↓
┌─────────────┐
│HITL_DECISION│ → Human Accept/Reject
└──────┬──────┘
       ↓ ACCEPT
┌─────────────┐
│  RECONCILE  │ → Build accounting entries
└──────┬──────┘
       ↓
┌─────────────┐
│   APPROVE   │ → Auto-approve or escalate
└──────┬──────┘
       ↓
┌─────────────┐
│   POSTING   │ → Post to ERP (Bigtool: ERP selection)
└──────┬──────┘
       ↓
┌─────────────┐
│   NOTIFY    │ → Send notifications (Bigtool: SendGrid/SES)
└──────┬──────┘
       ↓
┌─────────────┐
│  COMPLETE   │ → Final payload & audit log
└─────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation
```bash
# Clone the repository
git clone https://github.com/Sidd-15/langgraph-invoice-processing.git
cd langgraph-invoice-processing

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Application
```bash
python app.py
```

Visit `http://127.0.0.1:5000` in your browser.

## 📁 Project Structure
```
langgraph-invoice-processing/
├── agent.py              # LangGraph workflow orchestration
├── nodes.py              # 12 processing stage nodes
├── bigtool.py           # Dynamic tool selection
├── mcp_client.py        # MCP server integration
├── app.py               # Flask web application & UI
├── workflow.json        # Workflow configuration
├── requirements.txt     # Python dependencies
└── README.md
```

## 🔧 API Endpoints

### Process Invoice
```bash
POST /process
Content-Type: application/json

{
  "invoice_id": "INV-2024-001",
  "vendor_name": "Acme Corp",
  "vendor_tax_id": "TAX123",
  "amount": 15000,
  "currency": "USD",
  "line_items": [...]
}
```

### Get Pending Reviews
```bash
GET /human-review/pending
```

### Submit Human Decision
```bash
POST /human-review/decision
Content-Type: application/json

{
  "checkpoint_id": "CHK_1234567890",
  "decision": "ACCEPT",
  "notes": "Approved after review",
  "reviewer_id": "reviewer_001"
}
```

## 🎬 Demo

[▶️ Watch Demo Video](https://drive.google.com/file/d/13t0lCBVjFF89tBzigzDcejSM-jHz7006/view?usp=sharing)

## 🧪 Testing
```bash
# Start the server
python app.py

# In another terminal, test the workflow
curl -X POST http://localhost:5000/process \
  -H "Content-Type: application/json" \
  -d '{
    "invoice_id": "INV-2024-001",
    "vendor_name": "Acme Corp",
    "amount": 15000,
    "currency": "USD",
    "line_items": [{"desc": "Item", "qty": 10, "unit_price": 1500, "total": 15000}]
  }'
```

## 🛠️ Key Technologies

- **LangGraph** - Workflow orchestration with state management
- **Flask** - REST API and web UI
- **Python 3.8+** - Core implementation

## 📊 Workflow Configuration

The `workflow.json` defines:
- 12 processing stages (INTAKE → COMPLETE)
- Match threshold (0.90) for HITL trigger
- Bigtool pools for dynamic selection
- Checkpoint and queue configuration

## 🔍 Bigtool Pools

| Capability | Tools |
|------------|-------|
| OCR | Google Vision, Tesseract, AWS Textract |
| Enrichment | Clearbit, People Data Labs, Vendor DB |
| ERP Connector | SAP Sandbox, NetSuite, Mock ERP |
| Database | PostgreSQL, SQLite, DynamoDB |
| Email | SendGrid, SmartLead, AWS SES |

## 📝 License

This project is created as a submission for the LangGraph Invoice Processing Coding Task.

## 👤 Author

**Siddharth Mishra**

- GitHub: [@Sidd-15](https://github.com/Sidd-15)
- Email: [mishrasiddharth365@gmail.com]

## 🙏 Acknowledgments

Built with LangGraph, demonstrating advanced workflow orchestration, HITL patterns, and intelligent tool selection for enterprise invoice processing automation.
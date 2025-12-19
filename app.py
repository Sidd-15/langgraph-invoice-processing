from flask import Flask, request, jsonify, render_template_string
from agent import InvoiceProcessingAgent
import json

app = Flask(__name__)

with open("workflow.json") as f:
    workflow_config = json.load(f)

agent = InvoiceProcessingAgent(workflow_config)
checkpoints = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Invoice Processing - Langie Agent</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
        h1 { color: #333; font-size: 32px; margin-bottom: 10px; }
        .subtitle { color: #666; font-size: 14px; }
        .card { background: white; padding: 25px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
        h2 { color: #333; margin-bottom: 20px; font-size: 22px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; color: #555; font-weight: 600; }
        input, textarea { width: 100%; padding: 10px; border: 2px solid #e0e0e0; border-radius: 5px; font-size: 14px; }
        input:focus, textarea:focus { outline: none; border-color: #667eea; }
        button { background: #667eea; color: white; padding: 12px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; font-weight: 600; transition: all 0.3s; }
        button:hover { background: #5568d3; transform: translateY(-2px); box-shadow: 0 4px 12px rgba(102,126,234,0.4); }
        button:disabled { background: #ccc; cursor: not-allowed; transform: none; }
        .logs { background: #1e1e1e; color: #d4d4d4; padding: 20px; border-radius: 5px; font-family: 'Courier New', monospace; font-size: 13px; max-height: 400px; overflow-y: auto; }
        .log-line { margin-bottom: 5px; }
        .log-success { color: #4ec9b0; }
        .log-error { color: #f48771; }
        .log-warning { color: #dcdcaa; }
        .log-info { color: #569cd6; }
        .checkpoint-card { background: #fff3cd; border: 2px solid #ffc107; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .checkpoint-card h3 { color: #856404; margin-bottom: 15px; }
        .checkpoint-info { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-bottom: 20px; font-size: 14px; }
        .checkpoint-info div { padding: 8px; background: white; border-radius: 5px; }
        .checkpoint-info strong { color: #856404; }
        .btn-group { display: flex; gap: 10px; }
        .btn-accept { background: #28a745; }
        .btn-accept:hover { background: #218838; }
        .btn-reject { background: #dc3545; }
        .btn-reject:hover { background: #c82333; }
        .result-card { background: #d4edda; border: 2px solid #28a745; padding: 20px; border-radius: 10px; }
        .result-card.error { background: #f8d7da; border-color: #dc3545; }
        .result-card h3 { color: #155724; margin-bottom: 15px; }
        .result-card.error h3 { color: #721c24; }
        pre { background: white; padding: 15px; border-radius: 5px; overflow-x: auto; }
        .hidden { display: none; }
        .stage-progress { display: flex; gap: 5px; margin-bottom: 20px; flex-wrap: wrap; }
        .stage { padding: 8px 12px; background: #e0e0e0; border-radius: 5px; font-size: 12px; font-weight: 600; color: #666; }
        .stage.active { background: #667eea; color: white; animation: pulse 1.5s infinite; }
        .stage.completed { background: #28a745; color: white; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.6; } }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Langie - Invoice Processing Agent</h1>
            <p class="subtitle">LangGraph workflow with HITL checkpoints, Bigtool selection & MCP integration</p>
        </div>

        <div class="card">
            <h2>📥 Submit Invoice for Processing</h2>
            <form id="invoiceForm">
                <div class="form-group">
                    <label>Invoice ID:</label>
                    <input type="text" id="invoice_id" value="INV-2024-001" required>
                </div>
                <div class="form-group">
                    <label>Vendor Name:</label>
                    <input type="text" id="vendor_name" value="Acme Corp" required>
                </div>
                <div class="form-group">
                    <label>Vendor Tax ID:</label>
                    <input type="text" id="vendor_tax_id" value="TAX123">
                </div>
                <div class="form-group">
                    <label>Amount:</label>
                    <input type="number" id="amount" value="15000" required>
                </div>
                <div class="form-group">
                    <label>Currency:</label>
                    <input type="text" id="currency" value="USD" required>
                </div>
                <button type="submit" id="submitBtn">Process Invoice</button>
            </form>
        </div>

        <div id="stagesCard" class="card hidden">
            <h2>🔄 Workflow Stages</h2>
            <div class="stage-progress" id="stageProgress"></div>
        </div>

        <div id="checkpointCard" class="checkpoint-card hidden">
            <h3>⏸️ Human Review Required</h3>
            <div class="checkpoint-info" id="checkpointInfo"></div>
            <div class="btn-group">
                <button class="btn-accept" onclick="submitDecision('ACCEPT')">✓ Accept & Resume</button>
                <button class="btn-reject" onclick="submitDecision('REJECT')">✗ Reject Invoice</button>
            </div>
        </div>

        <div id="resultCard" class="card hidden">
            <div id="resultContent"></div>
        </div>

        <div class="card">
            <h2>📋 Execution Logs</h2>
            <div class="logs" id="logs">Waiting for workflow execution...</div>
        </div>
    </div>

    <script>
        const stages = ['INTAKE', 'UNDERSTAND', 'PREPARE', 'RETRIEVE', 'MATCH_TWO_WAY', 'CHECKPOINT_HITL', 'HITL_DECISION', 'RECONCILE', 'APPROVE', 'POSTING', 'NOTIFY', 'COMPLETE'];
        let currentCheckpointId = null;

        function addLog(message, type = 'info') {
            const logs = document.getElementById('logs');
            const time = new Date().toLocaleTimeString();
            const className = `log-${type}`;
            logs.innerHTML += `<div class="log-line ${className}">[${time}] ${message}</div>`;
            logs.scrollTop = logs.scrollHeight;
        }

        function updateStages(currentStage) {
            const stagesCard = document.getElementById('stagesCard');
            const stageProgress = document.getElementById('stageProgress');
            stagesCard.classList.remove('hidden');
            
            const currentIndex = stages.indexOf(currentStage);
            stageProgress.innerHTML = stages.map((stage, i) => {
                let className = 'stage';
                if (i < currentIndex) className += ' completed';
                else if (i === currentIndex) className += ' active';
                return `<div class="${className}">${stage}</div>`;
            }).join('');
        }

        document.getElementById('invoiceForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            document.getElementById('logs').innerHTML = '';
            document.getElementById('checkpointCard').classList.add('hidden');
            document.getElementById('resultCard').classList.add('hidden');
            document.getElementById('submitBtn').disabled = true;
            
            const payload = {
                invoice_id: document.getElementById('invoice_id').value,
                vendor_name: document.getElementById('vendor_name').value,
                vendor_tax_id: document.getElementById('vendor_tax_id').value,
                amount: parseFloat(document.getElementById('amount').value),
                currency: document.getElementById('currency').value,
                line_items: [
                    {
                        desc: "Sample Item",
                        qty: 10,
                        unit_price: parseFloat(document.getElementById('amount').value) / 10,
                        total: parseFloat(document.getElementById('amount').value)
                    }
                ]
            };

            addLog('🚀 Starting invoice processing workflow...', 'info');
            
            try {
                const response = await fetch('/process', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
                
                const result = await response.json();
                
                if (result.status === 'PAUSED') {
                    currentCheckpointId = result.checkpoint_id;
                    addLog('⏸️ Workflow PAUSED - Human review required', 'warning');
                    
                    document.getElementById('checkpointCard').classList.remove('hidden');
                    document.getElementById('checkpointInfo').innerHTML = `
                        <div><strong>Checkpoint ID:</strong> ${result.checkpoint_id}</div>
                        <div><strong>Invoice ID:</strong> ${payload.invoice_id}</div>
                        <div><strong>Vendor:</strong> ${payload.vendor_name}</div>
                        <div><strong>Amount:</strong> $${payload.amount.toLocaleString()}</div>
                        <div><strong>Reason:</strong> Match score below threshold</div>
                        <div><strong>Review URL:</strong> ${result.review_url}</div>
                    `;
                    updateStages('HITL_DECISION');
                } else if (result.status === 'COMPLETED') {
                    addLog('✅ Workflow completed successfully!', 'success');
                    showResult(result.final_payload, false);
                    updateStages('COMPLETE');
                    document.getElementById('submitBtn').disabled = false;
                }
            } catch (error) {
                addLog(`❌ Error: ${error.message}`, 'error');
                document.getElementById('submitBtn').disabled = false;
            }
        });

        async function submitDecision(decision) {
            if (!currentCheckpointId) return;
            
            addLog(`Human decision: ${decision}`, decision === 'ACCEPT' ? 'success' : 'error');
            
            try {
                const response = await fetch('/human-review/decision', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        checkpoint_id: currentCheckpointId,
                        decision: decision,
                        notes: `${decision} by reviewer`,
                        reviewer_id: 'reviewer_001'
                    })
                });
                
                const result = await response.json();
                
                document.getElementById('checkpointCard').classList.add('hidden');
                
                if (decision === 'ACCEPT') {
                    addLog('▶️ Resuming workflow...', 'info');
                    addLog('✅ Workflow completed successfully!', 'success');
                    updateStages('COMPLETE');
                } else {
                    addLog('⛔ Workflow terminated - Manual handling required', 'error');
                    updateStages('COMPLETE');
                }
                
                showResult(result.final_payload, decision === 'REJECT');
                document.getElementById('submitBtn').disabled = false;
                currentCheckpointId = null;
            } catch (error) {
                addLog(`❌ Error: ${error.message}`, 'error');
            }
        }

        function showResult(payload, isError) {
            const resultCard = document.getElementById('resultCard');
            const resultContent = document.getElementById('resultContent');
            
            resultCard.classList.remove('hidden');
            resultContent.className = isError ? 'result-card error' : 'result-card';
            resultContent.innerHTML = `
                <h3>${isError ? '⛔ Manual Handling Required' : '✅ Invoice Processing Complete'}</h3>
                <pre>${JSON.stringify(payload, null, 2)}</pre>
            `;
        }
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/process", methods=["POST"])
def process_invoice():
    invoice_payload = request.json
    thread_id = invoice_payload.get("invoice_id", "default")
    
    final_state = agent.execute(invoice_payload, thread_id)
    
    if final_state.values.get("review_checkpoint_id"):
        checkpoints[final_state.values["review_checkpoint_id"]] = {
            "thread_id": thread_id,
            "state": final_state.values
        }
        return jsonify({
            "status": "PAUSED",
            "checkpoint_id": final_state.values["review_checkpoint_id"],
            "review_url": f"/human-review/{final_state.values['review_checkpoint_id']}"
        })
    
    return jsonify({
        "status": "COMPLETED",
        "final_payload": final_state.values.get("final_payload")
    })

@app.route("/human-review/pending", methods=["GET"])
def get_pending_reviews():
    items = [
        {
            "checkpoint_id": chk_id,
            "invoice_id": data["state"]["invoice_payload"]["invoice_id"],
            "vendor_name": data["state"]["invoice_payload"]["vendor_name"],
            "amount": data["state"]["invoice_payload"]["amount"],
            "reason_for_hold": "Match score below threshold"
        }
        for chk_id, data in checkpoints.items()
    ]
    return jsonify({"items": items})

@app.route("/human-review/decision", methods=["POST"])
def submit_decision():
    data = request.json
    checkpoint_id = data["checkpoint_id"]
    decision = data["decision"]
    
    if checkpoint_id not in checkpoints:
        return jsonify({"error": "Checkpoint not found"}), 404
    
    thread_id = checkpoints[checkpoint_id]["thread_id"]
    final_state = agent.resume(thread_id, decision)
    
    del checkpoints[checkpoint_id]
    
    return jsonify({
        "resume_token": "RESUMED",
        "next_stage": "RECONCILE" if decision == "ACCEPT" else "COMPLETE",
        "final_payload": final_state.values.get("final_payload")
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
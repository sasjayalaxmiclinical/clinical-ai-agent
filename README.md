# Clinical Trial ADaM QC & Spec Validation Agent

An agentic AI prototype that bridges **clinical statistical programming (CDISC ADaM)** with **production Python, RAG, and structured LLM tool-calling**. 

Instead of relying on an LLM to manually read tables or perform math, this agent retrieves variable derivation rules from a **Statistical Analysis Plan (SAP)** via Retrieval-Augmented Generation (RAG) and delegates dataset inspection to deterministic **Python (`pandas`)** tools, outputting a GxP-friendly **Pydantic JSON** audit log.

---

## Architecture & Workflow

1. **RAG Spec Retriever (`FAISS`):** Indexes Statistical Analysis Plan (SAP) rules and retrieves exact variable derivation logic (e.g., `AGEGR1`, `SAFFL`).
2. **Deterministic Data Inspection Tool (`pandas`):** Queries `ADSL` datasets programmatically so data filtering and counts remain 100% deterministic.
3. **Structured Audit Output (`Pydantic`):** Enforces a strict `DiscrepancyReport` JSON schema (`qc_report.json`) suitable for downstream CI/CD pipelines or Human-in-the-Loop (HITL) clinical review.
4. **Cloud & LLM Agnostic:** Prototyped with Google Gemini (`gemini-2.5-flash`) and designed to swap seamlessly to **AWS Bedrock** (`anthropic.claude-3-5-sonnet`) inside a HIPAA/GxP-compliant VPC.

---

## Quickstart

### 1. Local Setup
```bash
git clone https://github.com
cd clinical-ai-agent
pip install -r requirements.txt
```

Set your API key as an environment variable (never hardcode keys):
```bash
# Windows CMD
set GOOGLE_API_KEY=your_api_key_here

# Mac/Linux
export GOOGLE_API_KEY=your_api_key_here
```

Run the QC agent:
```bash
python agent.py
```

### 2. Docker Execution (AWS ECS / Production Ready)
```bash
docker build -t clinical-qc-agent .
docker run -e GOOGLE_API_KEY=your_api_key_here clinical-qc-agent
```

---

## Sample Output (`qc_report.json`)
```json
{
  "variable_checked": "AGEGR1",
  "sap_rule_summary": "Categorized as '<65' if AGE < 65, and '>=65' if AGE >= 65.",
  "flagged_subjects": [
    "SUBJ-103"
  ],
  "qc_details": "Subject SUBJ-103 has AGE = 65, but AGEGR1 is '<65'. According to the SAP rule, AGEGR1 should be '>=65'.",
  "qc_status": "FAIL"
}
```

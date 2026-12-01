import os
import warnings
warnings.filterwarnings("ignore")

from pydantic import BaseModel, Field
from langchain_aws import ChatBedrockConverse, BedrockEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.tools import tool
from langchain.agents import create_agent
from mock_data import SAP_DOCUMENT, get_mock_adsl

# 1. AWS Region (Bedrock uses your standard AWS IAM credentials / AWS CLI profile)
AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")

# 2. Define Strict Clinical QC Schema using Pydantic
class DiscrepancyReport(BaseModel):
    variable_checked: str = Field(description="ADaM variable validated (e.g., AGEGR1)")
    sap_rule_summary: str = Field(description="Derivation rule retrieved from the SAP")
    flagged_subjects: list[str] = Field(description="List of USUBJIDs failing QC, or empty if none")
    qc_details: str = Field(description="Detailed explanation of each discrepancy found")
    qc_status: str = Field(description="PASS if zero discrepancies, FAIL otherwise")

# 3. Setup AWS Bedrock LLM (Claude 3.5 Sonnet) & Titan Embeddings
llm = ChatBedrockConverse(
    model="us.amazon.nova-pro-v1:0",
    region_name=AWS_REGION,
    temperature=0
)

embeddings = BedrockEmbeddings(
    model_id="amazon.titan-embed-text-v1",
    region_name=AWS_REGION
)

# 4. Build RAG Vector Store from SAP
vector_store = FAISS.from_texts([SAP_DOCUMENT], embedding=embeddings)
retriever = vector_store.as_retriever(search_kwargs={"k": 2})

# 5. Define Agent Tools
@tool
def search_sap_rules(query: str) -> str:
    """Search the Statistical Analysis Plan (SAP) for variable derivation rules."""
    docs = retriever.invoke(query)
    return "\n".join([doc.page_content for doc in docs])

@tool
def inspect_adsl_data(filter_condition: str = "all") -> str:
    """Inspect the ADSL dataset. Pass 'all' or a pandas query string."""
    df = get_mock_adsl()
    try:
        if filter_condition != "all":
            df = df.query(filter_condition)
        return df.to_markdown(index=False)
    except Exception as e:
        return f"Query error: {str(e)}"

# 6. Create Agent with Structured Output
clinical_agent = create_agent(
    model=llm,
    tools=[search_sap_rules, inspect_adsl_data],
    response_format=DiscrepancyReport
)

# 7. Run QC Check & Save Clean Report
if __name__ == "__main__":
    prompt = (
        "Check the SAP derivation rule for AGEGR1, then inspect the ADSL dataset "
        "to verify if all subjects are categorized correctly."
    )
    print("Running AWS Bedrock Clinical QC Agent...\n")
    result = clinical_agent.invoke({"messages": [("user", prompt)]})

    report: DiscrepancyReport = result["structured_response"]
    json_output = report.model_dump_json(indent=2)

    print(json_output)
    with open("qc_report_bedrock.json", "w") as f:
        f.write(json_output)
    print("\nSuccess! AWS Bedrock report saved to qc_report_bedrock.json")

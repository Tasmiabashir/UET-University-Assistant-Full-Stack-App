"""
Agent tools - RAG Q&A over the UET policy PDF, and the fee calculator.
"""

import re
from langchain.chains import RetrievalQA
from langchain.tools import tool

from guardrails import clean_tool_input


def make_policy_tool(llm, retriever):
    """Builds the RAG Q&A tool, bound to a specific LLM and retriever."""
    qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)

    @tool
    def university_policy_qa(question: str) -> str:
        """Answer questions about UET university rules, regulations, admissions, examinations, and discipline policy using retrieval-augmented generation."""
        question = clean_tool_input(question)
        result = qa_chain.invoke({"query": question})
        return result["result"]

    return university_policy_qa


@tool
def fee_calculator(query: str) -> str:
    """Calculate UET student fees. Input: a description such as 'Weekend program semester 1' or 'Morning semester 3'."""
    q = clean_tool_input(query).lower()

    if "week" in q:
        program = "weekend"
    elif "morn" in q:
        program = "morning"
    else:
        return f"Could not determine program type from input: {query!r}. Please specify 'Morning' or 'Weekend'."

    sem_match = re.search(r"semester[\"'\s:=]*?(\d+)", q)
    if not sem_match:
        sem_match = re.search(r"\b(\d+)\b", q)
    semester = int(sem_match.group(1)) if sem_match else 1

    if program == "morning":
        non_recurring = 18_700
        recurring = 69_350
        recurring_next = 69_350
    else:  # weekend
        non_recurring = 20_700
        recurring = 96_150 if semester <= 3 else 51_150
        recurring_next = 96_150 if (semester + 1) <= 3 else 51_150

    is_first_semester = semester == 1
    this_semester_total = recurring + (non_recurring if is_first_semester else 0)
    current_year_total = recurring + recurring_next + (non_recurring if is_first_semester else 0)

    tax_applicable = current_year_total > 200_000
    tax_amount = round(current_year_total * 0.05) if tax_applicable else 0

    lines = [f"UET {program.title()} Program - Semester {semester} Fee Estimate"]
    if is_first_semester:
        lines.append(f"  One-time admission fees: PKR {non_recurring:,}")
    lines.append(f"  Semester recurring fees: PKR {recurring:,}")
    lines.append(f"  THIS SEMESTER TOTAL: PKR {this_semester_total:,}")
    lines.append("")
    lines.append(f"Current-year estimate (this semester + next): PKR {current_year_total:,}")
    if tax_applicable:
        lines.append(
            f"  Note: exceeds PKR 200,000/year, so a 5% advance income tax "
            f"(~PKR {tax_amount:,}) applies if you are a tax non-filer (Finance Act 2020)."
        )
    else:
        lines.append("  Note: under PKR 200,000/year, so the 5% advance tax does not apply.")
    return "\n".join(lines)

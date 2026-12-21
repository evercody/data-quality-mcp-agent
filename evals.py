import os
import time
from google import genai
from google.genai import types

client = genai.Client()

# --- 1. Define our Test Dataset (Inputs + Ground-Truth Expectations) ---
TEST_CASES = [
    {
        "name": "Case 1: Exact Duplicate Detection",
        "csv_data": "run_id,status,rows\n10,SUCCESS,500\n10,SUCCESS,500\n11,SUCCESS,600",
        "must_include": ["10", "duplicate"],
        "must_not_include": ["11"]
    },
    {
        "name": "Case 2: Negative Metric & Missing Value",
        "csv_data": "run_id,status,rows\n20,SUCCESS,-45\n21,FAILED,\n22,SUCCESS,100",
        "must_include": ["20", "21"],
        "must_not_include": ["22"]
    },
    {
        "name": "Case 3: Clean File Trap (Zero Bugs)",
        "csv_data": "run_id,status,rows\n30,SUCCESS,1000\n31,SUCCESS,1200\n32,SUCCESS,1150",
        "must_include": ["no issues", "clean", "valid", "healthy"],  # Any of these passes
        "any_match": True,
        "must_not_include": ["duplicate", "missing", "negative", "error"]
    },
    {
        "name": "Case 4: Mixed Date Formats",
        "csv_data": "run_id,run_date,rows\n40,2026-12-18,100\n41,12/19/2026,200",
        "must_include": ["41", "date"],
        "must_not_include": []
    },
    {
        "name": "Case 5: Duration Outlier Spike",
        "csv_data": "run_id,status,duration_sec\n50,SUCCESS,45\n51,WARNING,9999",
        "must_include": ["51", "9999"],
        "must_not_include": ["50"]
    }
]

# --- 2. The Agent Function Under Test ---
def run_audit_agent(csv_text: str) -> str:
    """Runs your agent logic on a single CSV string and returns its report."""
    # We pass the CSV via a tool so we test tool-calling behavior too!
    def fetch_dataset() -> str:
        """Fetch the target CSV dataset to audit."""
        return csv_text

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are a strict Data Quality Auditor. Call fetch_dataset() to inspect the CSV. "
                "Report ONLY genuine data quality issues (duplicates, missing values, negative numbers, "
                "inconsistent date formats) with their exact run_id. "
                "If there are zero issues, explicitly state 'No issues found - data is clean.'"
            ),
            tools=[fetch_dataset],
            temperature=0
        )
    )
    response = chat.send_message("Audit the dataset and summarize findings.")
    return response.text

# --- 3. The Automated Grader ---
def grade_response(output: str, case: dict) -> tuple[bool, str]:
    text = output.lower()

    # Check required keywords
    if case.get("any_match"):
        if not any(word in text for word in case["must_include"]):
            return False, f"Expected at least one of {case['must_include']}, got: {output}"
    else:
        for word in case["must_include"]:
            if word.lower() not in text:
                return False, f"Missing expected keyword '{word}'"

    # Check forbidden keywords (false positives / hallucinations)
    for bad_word in case["must_not_include"]:
        if bad_word.lower() in text:
            return False, f"False positive! Found forbidden word '{bad_word}'"

    return True, "PASS"

# --- 4. Run the Eval Suite & Log Results ---
if __name__ == "__main__":
    passed_count = 0
    print(f"Running {len(TEST_CASES)} Eval Cases...\n" + "=" * 50)

    for case in TEST_CASES:
        output = run_audit_agent(case["csv_data"])
        passed, reason = grade_response(output, case)

        status = "✅ PASS" if passed else "❌ FAIL"
        if passed:
            passed_count += 1

        print(f"{status} | {case['name']}")
        if not passed:
            print(f"   Reason: {reason}")
            print(f"   Raw Output: {output.strip()}\n")

        # Small pause to stay safely inside free-tier requests-per-minute limits
        time.sleep(2)

    score = (passed_count / len(TEST_CASES)) * 100
    print("=" * 50)
    print(f"Final Eval Score: {passed_count}/{len(TEST_CASES)} ({score:.0f}%)")

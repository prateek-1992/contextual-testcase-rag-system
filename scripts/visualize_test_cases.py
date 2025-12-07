#!/usr/bin/env python3
"""
Script to parse test cases JSON response and generate an HTML visualization.
Usage:
    python visualize_test_cases.py <input_json_file> [output_html_file]
    or
    python visualize_test_cases.py (reads from stdin)
"""

import json
import sys
import re
from typing import Dict, List, Any
from datetime import datetime


def parse_test_case(test_case_text: str) -> Dict[str, Any]:
    """Parse a single test case from the formatted text."""
    test_case = {
        "id": "",
        "title": "",
        "preconditions": "",
        "steps": [],
        "expected_result": "",
        "priority": "",
        "type": "",
    }

    # Extract Test Case ID
    id_match = re.search(r"Test Case ID:\s*(TC-\d+)", test_case_text)
    if id_match:
        test_case["id"] = id_match.group(1)

    # Extract Title
    title_match = re.search(
        r"Title:\s*(.+?)(?:\n|Preconditions:)", test_case_text, re.DOTALL
    )
    if title_match:
        test_case["title"] = title_match.group(1).strip()

    # Extract Preconditions
    preconditions_match = re.search(
        r"Preconditions:\s*(.+?)(?:\n|Steps:)", test_case_text, re.DOTALL
    )
    if preconditions_match:
        test_case["preconditions"] = preconditions_match.group(1).strip()

    # Extract Steps
    steps_match = re.search(
        r"Steps:\s*(.+?)(?:\n|Expected Result:)", test_case_text, re.DOTALL
    )
    if steps_match:
        steps_text = steps_match.group(1)
        # Split by numbered steps
        step_lines = re.findall(r"\d+\.\s*(.+?)(?=\d+\.|$)", steps_text, re.DOTALL)
        test_case["steps"] = [step.strip() for step in step_lines if step.strip()]

    # Extract Expected Result
    expected_match = re.search(
        r"Expected Result:\s*(.+?)(?:\n|Priority:)", test_case_text, re.DOTALL
    )
    if expected_match:
        test_case["expected_result"] = expected_match.group(1).strip()

    # Extract Priority
    priority_match = re.search(r"Priority:\s*(High|Medium|Low)", test_case_text)
    if priority_match:
        test_case["priority"] = priority_match.group(1)

    # Extract Type
    type_match = re.search(r"Type:\s*(Functional|Negative|Edge Case)", test_case_text)
    if type_match:
        test_case["type"] = type_match.group(1)

    return test_case


def parse_test_cases(test_cases_text: str) -> List[Dict[str, Any]]:
    """Parse all test cases from the text."""
    # Split by the separator "---"
    test_case_blocks = re.split(r"---\n", test_cases_text)

    parsed_cases = []
    for block in test_case_blocks:
        block = block.strip()
        if block and "Test Case ID:" in block:
            parsed_case = parse_test_case(block)
            if parsed_case["id"]:  # Only add if we found an ID
                parsed_cases.append(parsed_case)

    return parsed_cases


def get_priority_color(priority: str) -> str:
    """Get color class for priority."""
    priority_lower = priority.lower()
    if priority_lower == "high":
        return "priority-high"
    elif priority_lower == "medium":
        return "priority-medium"
    else:
        return "priority-low"


def get_type_color(type_str: str) -> str:
    """Get color class for test type."""
    type_lower = type_str.lower()
    if "functional" in type_lower:
        return "type-functional"
    elif "negative" in type_lower:
        return "type-negative"
    elif "edge" in type_lower:
        return "type-edge"
    else:
        return "type-other"


def generate_html(
    data: Dict[str, Any], output_file: str = "test_cases_visualization.html"
):
    """Generate HTML visualization from the JSON data."""

    # Parse test cases
    test_cases = parse_test_cases(data.get("test_cases", ""))
    context_used = data.get("context_used") or []  # Handle None
    context_summary = data.get("context_summary")  # Can be None or dict
    prd_filename = data.get("prd_filename", "Unknown")
    
    # Determine context count for stats
    context_count = len(context_used) if context_used else (context_summary.get("count", 0) if context_summary else 0)

    # Generate HTML
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Cases Visualization - {prd_filename}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header .meta {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .stats {{
            display: flex;
            justify-content: space-around;
            padding: 20px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }}
        
        .stat-item {{
            text-align: center;
        }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }}
        
        .stat-label {{
            color: #6c757d;
            font-size: 0.9em;
        }}
        
        .content {{
            padding: 30px;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section-title {{
            font-size: 1.8em;
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}
        
        .test-case {{
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 25px;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        
        .test-case:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }}
        
        .test-case-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            flex-wrap: wrap;
            gap: 10px;
        }}
        
        .test-case-id {{
            font-size: 1.3em;
            font-weight: bold;
            color: #667eea;
        }}
        
        .test-case-title {{
            font-size: 1.2em;
            font-weight: 600;
            color: #333;
            flex: 1;
            margin-left: 10px;
        }}
        
        .badges {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        
        .badge {{
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
        }}
        
        .priority-high {{
            background: #fee;
            color: #c33;
        }}
        
        .priority-medium {{
            background: #ffeaa7;
            color: #d63031;
        }}
        
        .priority-low {{
            background: #d5f4e6;
            color: #00b894;
        }}
        
        .type-functional {{
            background: #e3f2fd;
            color: #1976d2;
        }}
        
        .type-negative {{
            background: #ffebee;
            color: #c62828;
        }}
        
        .type-edge {{
            background: #f3e5f5;
            color: #7b1fa2;
        }}
        
        .test-case-section {{
            margin-top: 15px;
        }}
        
        .test-case-section h4 {{
            color: #555;
            margin-bottom: 8px;
            font-size: 1em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .test-case-section p,
        .test-case-section ul {{
            color: #666;
            margin-left: 20px;
        }}
        
        .test-case-section ul {{
            list-style: none;
            padding-left: 0;
        }}
        
        .test-case-section li {{
            margin: 8px 0;
            padding-left: 25px;
            position: relative;
        }}
        
        .test-case-section li:before {{
            content: "→";
            position: absolute;
            left: 0;
            color: #667eea;
            font-weight: bold;
        }}
        
        .context-section {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            border-radius: 8px;
            padding: 20px;
            margin-top: 20px;
        }}
        
        .context-item {{
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 6px;
            border-left: 3px solid #ffc107;
        }}
        
        .context-item pre {{
            white-space: pre-wrap;
            word-wrap: break-word;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            color: #555;
        }}
        
        .context-summary {{
            background: #e8f5e9;
            border-left: 4px solid #4caf50;
            border-radius: 8px;
            padding: 20px;
            margin-top: 20px;
        }}
        
        .context-summary-item {{
            background: white;
            padding: 12px 15px;
            margin: 8px 0;
            border-radius: 6px;
            border-left: 3px solid #4caf50;
            font-size: 0.95em;
        }}
        
        .context-summary-item strong {{
            color: #2e7d32;
            display: block;
            margin-bottom: 5px;
        }}
        
        .context-info {{
            background: #fff3cd;
            padding: 15px;
            border-radius: 6px;
            margin-bottom: 15px;
            border-left: 4px solid #ffc107;
        }}
        
        .context-info p {{
            margin: 5px 0;
            color: #856404;
        }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: #6c757d;
            background: #f8f9fa;
            border-top: 2px solid #e9ecef;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8em;
            }}
            
            .stats {{
                flex-direction: column;
                gap: 15px;
            }}
            
            .test-case-header {{
                flex-direction: column;
                align-items: flex-start;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 Test Cases Report</h1>
            <div class="meta">
                <p>Generated from: <strong>{prd_filename}</strong></p>
                <p>Generated on: <strong>{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</strong></p>
            </div>
        </div>
        
        <div class="stats">
            <div class="stat-item">
                <div class="stat-number">{len(test_cases)}</div>
                <div class="stat-label">Total Test Cases</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{sum(1 for tc in test_cases if tc.get("priority", "").lower() == "high")}</div>
                <div class="stat-label">High Priority</div>
            </div>
            <div class="stat-item">
                <div class="stat-number">{context_count}</div>
                <div class="stat-label">Context Sources</div>
            </div>
        </div>
        
        <div class="content">
            <div class="section">
                <h2 class="section-title">📋 Test Cases</h2>
"""

    # Add each test case
    for test_case in test_cases:
        priority_class = get_priority_color(test_case.get("priority", ""))
        type_class = get_type_color(test_case.get("type", ""))

        html += f"""
                <div class="test-case">
                    <div class="test-case-header">
                        <div class="test-case-id">{test_case.get("id", "N/A")}</div>
                        <div class="test-case-title">{test_case.get("title", "No Title")}</div>
                        <div class="badges">
                            <span class="badge {priority_class}">{test_case.get("priority", "N/A")}</span>
                            <span class="badge {type_class}">{test_case.get("type", "N/A")}</span>
                        </div>
                    </div>
"""

        if test_case.get("preconditions"):
            html += f"""
                    <div class="test-case-section">
                        <h4>📌 Preconditions</h4>
                        <p>{test_case.get("preconditions")}</p>
                    </div>
"""

        if test_case.get("steps"):
            html += """
                    <div class="test-case-section">
                        <h4>👣 Steps</h4>
                        <ul>
"""
            for step in test_case.get("steps", []):
                html += f"                            <li>{step}</li>\n"
            html += """
                        </ul>
                    </div>
"""

        if test_case.get("expected_result"):
            html += f"""
                    <div class="test-case-section">
                        <h4>✅ Expected Result</h4>
                        <p>{test_case.get("expected_result")}</p>
                    </div>
"""

        html += """
                </div>
"""

    # Add context section
    if context_used or context_summary:
        html += """
            </div>
            
            <div class="section">
                <h2 class="section-title">📚 Knowledge Base Context</h2>"""
        
        # Show full context if available
        if context_used:
            html += """
                <div class="context-info">
                    <p><strong>ℹ️ Full Context Available</strong></p>
                    <p>Complete context from knowledge base is shown below.</p>
                </div>
                <div class="context-section">
"""
            for idx, context in enumerate(context_used, 1):
                html += f"""
                    <div class="context-item">
                        <strong>Reference {idx}:</strong>
                        <pre>{context}</pre>
                    </div>
"""
            html += """
                </div>"""
        
        # Show context summary if full context not available
        elif context_summary:
            html += f"""
                <div class="context-info">
                    <p><strong>ℹ️ Context Summary</strong></p>
                    <p>Full context not included in response (to reduce payload size). Showing summary of {context_summary.get('count', 0)} knowledge base references used.</p>
                </div>
                <div class="context-summary">
"""
            topics = context_summary.get("topics", [])
            for idx, topic in enumerate(topics, 1):
                html += f"""
                    <div class="context-summary-item">
                        <strong>Reference {idx}:</strong>
                        {topic}
                    </div>
"""
            html += """
                </div>"""
        
        html += """
            </div>
"""

    html += """
        </div>
        
        <div class="footer">
            <p>Generated by QA Test Case Generator API</p>
        </div>
    </div>
</body>
</html>
"""

    # Write to file
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✅ HTML visualization generated successfully: {output_file}")
    print(f"📊 Total test cases: {len(test_cases)}")
    if context_used:
        print(f"📚 Context references (full): {len(context_used)}")
    elif context_summary:
        print(f"📚 Context references (summary): {context_summary.get('count', 0)}")
    else:
        print("📚 Context references: 0")


def main():
    """Main function to handle command line arguments."""
    if len(sys.argv) > 1:
        # Read from file
        input_file = sys.argv[1]
        output_file = (
            sys.argv[2] if len(sys.argv) > 2 else "test_cases_visualization.html"
        )

        with open(input_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        # Read from stdin
        print("Paste your JSON response (press Ctrl+D when done):")
        try:
            json_input = sys.stdin.read()
            data = json.loads(json_input)
            output_file = "test_cases_visualization.html"
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON: {e}", file=sys.stderr)
            sys.exit(1)

    generate_html(data, output_file)


if __name__ == "__main__":
    main()

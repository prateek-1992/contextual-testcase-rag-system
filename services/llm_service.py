from langchain_google_genai import ChatGoogleGenerativeAI

from typing import Optional
from langchain_core.messages import SystemMessage, HumanMessage
import re


class LLMService:
    def __init__(self, model_name: str):
        """Initialize Gemini LLM via LangChain"""
        self.model_name = model_name
        self.model = ChatGoogleGenerativeAI(
            model=model_name,
        )

    def generate(
        self,
        human_prompt: str,
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Generate text using Gemini

        Args:
            human_prompt: The user prompt
            system_prompt: Optional system instructions

        Returns:
            Generated text response
        """
        messages = []

        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))

        messages.append(HumanMessage(content=human_prompt))

        response = self.model.invoke(messages)

        return str(response.content)

    def generate_test_cases(
        self, prd_content: str, context: str, user_prompt: Optional[str] = None
    ) -> str:
        """
        Generate test cases based on PRD and context

        Args:
            prd_content: The PRD text
            context: Retrieved similar test cases
            user_prompt: User's query/instructions (may contain quantity requirements)

        Returns:
            Generated test cases as string
        """
        # Extract quantity from user prompt if specified
        quantity = None
        if user_prompt:
            # Look for patterns like "only 1", "just 2", "exactly 3", "1 test case", etc.
            quantity_match = re.search(
                r"(?:only|just|exactly|precisely)\s+(\d+)", user_prompt, re.IGNORECASE
            )
            if not quantity_match:
                quantity_match = re.search(
                    r"(\d+)\s+(?:test\s+case|testcase)", user_prompt, re.IGNORECASE
                )
            if quantity_match:
                quantity = int(quantity_match.group(1))

        system_prompt = """You are a senior QA engineer with expertise in creating comprehensive, actionable test cases.

QUALITY CRITERIA FOR TEST CASES:
1. **Actionable**: Each step must be specific and executable by a tester
2. **Complete**: Include all necessary preconditions, clear steps, and verifiable expected results
3. **Independent**: Each test case should be able to run standalone
4. **Traceable**: Test cases should directly map to requirements/features
5. **Realistic**: Test scenarios should reflect real-world usage patterns
6. **Coverage**: When multiple test cases are requested, ensure diverse coverage (happy path, edge cases, negative scenarios)

TEST CASE BEST PRACTICES:
- Preconditions should list ALL necessary setup (user logged in, data exists, permissions set, etc.)
- Steps should be numbered, sequential, and specific (include UI elements, data values, actions)
- Expected results should be measurable and verifiable (not vague like "it works")
- Priority: High = critical functionality, Medium = important but not blocking, Low = nice-to-have
- Type: Functional = normal operation, Negative = invalid inputs/error handling, Edge Case = boundary conditions

IMPORTANT: 
- Follow the user's explicit instructions EXACTLY (especially quantity requirements)
- Use reference test cases as style/format examples, but adapt to the current requirements
- Ensure each test case is self-contained and can be executed independently"""

        # Build user message with structured approach
        user_message_parts = []

        # 1. User request (highest priority)
        if user_prompt:
            user_message_parts.append(f"""## USER REQUEST
{user_prompt}

**CRITICAL**: Follow this request exactly. If a specific number of test cases is mentioned, generate EXACTLY that number - no more, no less.""")

        # 2. Reference test cases (use as examples/patterns)
        if context:
            user_message_parts.append(f"""## REFERENCE TEST CASES (Use as Style Examples)
These are similar test cases from the knowledge base. Use them to understand:
- Format and structure expectations
- Level of detail required
- How to write clear steps and expected results
- Appropriate use of preconditions

{context}

**Note**: Adapt the style and patterns from these examples, but create test cases specific to the current requirements.""")

        # 3. Product requirements (source of truth)
        if prd_content:
            user_message_parts.append(f"""## PRODUCT REQUIREMENTS DOCUMENT (PRD)
Use this as the primary source for understanding what needs to be tested. Extract specific requirements, validations, and business rules.

{prd_content}""")
        elif not context:
            # If no PRD and no context, still provide guidance
            user_message_parts.append("""## CONTEXT
No PRD or reference test cases provided. Generate test cases based solely on the user's request.""")

        # 4. Quantity constraint (if specified)
        if quantity:
            user_message_parts.append(f"""
## QUANTITY CONSTRAINT
**MANDATORY**: Generate EXACTLY {quantity} test case(s). Stop after generating {quantity} test case(s). Do not generate additional test cases.""")

        # 5. Output format with quality guidelines
        user_message_parts.append("""
## OUTPUT FORMAT
Generate test cases using this exact format. Ensure each field is complete and specific:

---
Test Case ID: TC-XXX
Title: [Clear, concise title describing what is being tested]
Preconditions: 
- [Specific precondition 1]
- [Specific precondition 2]
- [Any data, user state, or system setup required]
Steps:
1. [Specific action with UI element/data value]
2. [Next specific action]
3. [Continue with numbered steps]
Expected Result: [Measurable, verifiable outcome - be specific about what should happen, what should be displayed, what state should change]
Priority: High/Medium/Low
Type: Functional/Negative/Edge Case
---

QUALITY CHECKLIST (before finalizing):
✓ Each step is specific and actionable
✓ Expected result is measurable and verifiable
✓ Preconditions are complete and realistic
✓ Test case maps to a specific requirement/feature
✓ Title clearly describes the test scenario""")

        user_message = "\n\n".join(user_message_parts)

        response = self.generate(user_message, system_prompt=system_prompt)
        return response

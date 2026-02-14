"""
Interface for all LLM interactions.
Abstracts away the specific API calls for different providers.
"""

import json
import os
from autonomous_app_writer import config
from autonomous_app_writer.core.logging_setup import get_logger

logger = get_logger(__name__)

class MockLLMService:
    """
    A mock LLM service that returns structured responses based on the prompt content.
    Used when no API keys are available or for testing.
    """
    def __init__(self):
        logger.info("Initializing Mock LLM Service.")

    def generate_text(self, prompt, model=config.DEFAULT_MAIN_MODEL, temperature=0.7):
        """
        Returns a mock response based on keywords in the prompt.
        """
        logger.debug(f"Mock LLM received prompt: {prompt[:100]}...")

        prompt_lower = prompt.lower()

        # 1. Requirements Agent - Clarification Question
        if "ask one single, critical question" in prompt_lower:
            return "What specific features do you envision for the user interface?"

        # 2. Requirements Agent - User Simulation
        if "answer this question" in prompt_lower:
            return "I want a simple, clean interface with a dark mode option."

        # 3. Requirements Agent - Structure Requirements (JSON)
        if "output the result as a json object" in prompt_lower or "structured_requirements" in prompt_lower:
            return json.dumps({
                "user_personas": ["General User", "Admin"],
                "functional_requirements": [
                    "User can log in",
                    "User can create a new item",
                    "User can view items"
                ],
                "non_functional_requirements": [
                    "Response time < 200ms",
                    "Secure storage"
                ],
                "out_of_scope": ["Mobile app"]
            })

        # 4. Architecture Agent (JSON)
        if "design the software architecture" in prompt_lower:
            return json.dumps({
                "architecture_pattern": "Monolithic",
                "technology_stack": {
                    "frontend": "HTML/CSS/JS",
                    "backend": "Python/Flask",
                    "database": "SQLite"
                },
                "component_breakdown": [
                    "Web Server",
                    "Database"
                ],
                "design_rationale": "Simple and effective for small scale apps."
            })

        # 5. UI/UX Agent (JSON)
        if "design the user interface" in prompt_lower:
            return json.dumps({
                "color_palette": {
                    "primary": "#336699",
                    "secondary": "#99ccff",
                    "accent": "#ff9900"
                },
                "typography": {
                    "headings": "Roboto",
                    "body": "Open Sans"
                },
                "user_flows": {
                    "login_flow": "User enters credentials -> Server validates -> Redirect to Dashboard"
                },
                "wireframes": [
                    "Login Screen: Email input, Password input, Login button"
                ]
            })

        # 6. Project Lifecycle Manager - Decompose Tasks (JSON)
        if "decompose the work into a detailed list of tasks" in prompt_lower:
            return json.dumps([
                {"description": "Design database schema", "agent": "DatabaseAgent"},
                {"description": "Implement authentication API", "agent": "BackendCoderAgent"},
                {"description": "Create login page", "agent": "FrontendCoderAgent"},
                {"description": "Test authentication flow", "agent": "E2ETesterAgent"}
            ])

        # 7. Coding Agents - Generate Code
        if "write the code for" in prompt_lower or "implement" in prompt_lower:
            if "backend" in prompt_lower:
                return """
```python
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/api/resource', methods=['GET'])
def get_resource():
    return jsonify({"message": "Hello from Backend!"})
```
"""
            elif "frontend" in prompt_lower:
                return """
```html
<!DOCTYPE html>
<html>
<head><title>App</title></head>
<body><h1>Hello from Frontend!</h1></body>
</html>
```
"""
            elif "database" in prompt_lower:
                return """
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL
);
```
"""
            else:
                 return """
```python
def main():
    print("Hello World")

if __name__ == "__main__":
    main()
```
"""

        # 8. Coding Agents - Critique
        if "critique the following code" in prompt_lower:
             # Return the code as is for the mock, maybe wrapped in a block
             # Extract code from prompt if possible, or just return a generic improvement
             return """
```python
# Refined code based on critique
def refined_function():
    print("This is refined code.")
```
"""

        # 9. Unit Tester Agent
        if "write unit tests for" in prompt_lower:
             return """
```python
import unittest

class TestApp(unittest.TestCase):
    def test_example(self):
        self.assertTrue(True)
```
"""

        # 10. E2E Tester Agent
        if "write end-to-end test scripts" in prompt_lower:
            return json.dumps({
                "login_flow": """
import time
def test_login_flow():
    print("Simulating login flow...")
    time.sleep(1)
    assert True
"""
            })

        # 11. System 5 - Policy (JSON) - CHECK THIS BEFORE SYSTEM 4
        if "review the current policies" in prompt_lower or "system 5" in prompt_lower:
             return json.dumps({
                "agent_mission": "Autonomously create robust, user-centric applications.",
                "ethical_guidelines": {
                    "data_privacy": "Prioritize user data privacy and security.",
                    "responsible_ai": "Ensure transparency and fairness in AI use.",
                    "security": "Adhere to high security standards."
                },
                "development_philosophy": {
                    "code_maintainability": "Write clean, well-documented code.",
                    "testing": "All code must have tests."
                },
                "success_criteria": "Deliver functional applications."
            })

        # 12. System 4 - Insights (JSON)
        if "analyze the following data collected" in prompt_lower or "synthesize the key insights" in prompt_lower:
            return json.dumps({
                "tech_trends": ["AI-driven development", "Rust adoption"],
                "security_threats": ["Supply chain attacks", "API vulnerabilities"],
                "ux_ui_trends": ["Dark mode", "Voice interfaces"]
            })

        # Default fallback
        return "Mock response: processed prompt."


class LLMService:
    """
    A wrapper for interacting with a Large Language Model.
    """
    def __init__(self, provider=config.LLM_PROVIDER, api_key=None):
        self.provider = provider
        self.api_key = api_key
        self.cache = {}
        logger.info(f"Initializing LLM Service with provider: {self.provider}")

        if self.provider == "openai" and not self.api_key:
            self.api_key = config.OPENAI_API_KEY
        elif self.provider == "google" and not self.api_key:
            self.api_key = config.GOOGLE_API_KEY
        # Add other providers like 'anthropic' here
        
        self.use_mock = False
        if not self.api_key:
            logger.warning(f"API key for {self.provider} is not configured. Switching to MockLLMService.")
            self.use_mock = True
            self.mock_service = MockLLMService()

    def generate_text(self, prompt, model=config.DEFAULT_MAIN_MODEL, temperature=0.7):
        """
        Generates text using the configured LLM.
        """
        if self.use_mock:
            return self.mock_service.generate_text(prompt, model, temperature)

        cache_key = (prompt, model, temperature)
        if cache_key in self.cache:
            logger.info("Returning cached LLM response.")
            return self.cache[cache_key]

        logger.debug(f"Generating text with model {model} and temperature {temperature}")
        
        # This is where actual API calls would go if keys were present.
        # Since we switched to mock if no key, this part is unreachable without keys.
        return f"Error: API key missing for {self.provider}"


    def parse_json_response(self, response_str):
        """
        Safely parses a JSON object from an LLM's string response,
        which may include markdown code blocks.
        """
        logger.debug(f"Parsing JSON from response: {response_str[:100]}...")
        try:
            # Find the start and end of the JSON block by looking for first { or [
            first_brace = response_str.find('{')
            first_bracket = response_str.find('[')

            json_start = -1
            json_end = -1

            # Determine if it's an object or a list based on which comes first
            if first_brace != -1 and (first_bracket == -1 or first_brace < first_bracket):
                # Probably an object
                json_start = first_brace
                json_end = response_str.rfind('}') + 1
            elif first_bracket != -1:
                # Probably a list
                json_start = first_bracket
                json_end = response_str.rfind(']') + 1
            
            if json_start == -1 or json_end == 0:
                # Try to parse the whole string if no brackets found, it might be just json
                try:
                    return json.loads(response_str)
                except:
                     raise ValueError("No JSON object or list found in the response.")

            json_str = response_str[json_start:json_end]
            return json.loads(json_str)
        except Exception as e:
            logger.error(f"Failed to parse JSON response: {e}\nResponse was: {response_str}")
            raise

# A default instance to be used across the application
default_llm_service = LLMService()

def get_llm_service():
    """
    Returns the default LLM service instance.
    """
    return default_llm_service

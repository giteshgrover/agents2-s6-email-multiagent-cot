# Multi-Agent Email System with Chain-of-Thought

A sophisticated multi-agent system that processes user queries through a structured pipeline of perception, memory, decision-making, and action execution. The system uses Google's Gemini AI and the Model Context Protocol (MCP) to break down complex tasks into manageable steps.

## Architecture Overview

This system implements a multi-agent architecture with four distinct components that work together to process and execute user queries:

```
User Query
    ↓
[Perception] → Extract facts and context
    ↓
[Memory] → Retrieve user preferences
    ↓
[Decider] → Make decisions (iterative loop)
    ↓
[Action] → Execute tools via MCP server
    ↓
Result/Completion
```

## Components

### 1. **Perception** (`perception.py`)

The Perception agent is responsible for understanding and extracting relevant facts from user queries. It uses Google's Gemini AI to analyze the input and extract structured information that will be used by subsequent agents.

**Key Features:**
- Extracts facts and context from natural language queries
- Uses Gemini 2.0 Flash model for fast processing
- Implements timeout handling (10 seconds) to prevent hanging
- Returns extracted facts as text that enriches the original query

**Function:**
- `extract_facts_from_user_query(client, user_query)`: Analyzes the user query and returns extracted facts

### 2. **Memory** (`memory.py`)

The Memory component stores and retrieves user preferences and contextual information. Currently, it returns hardcoded user preferences, but can be extended to use persistent storage.

**Current User Preferences:**
- User's email address: `gitesh.grover@gmail.com`
- User's name: `Gitesh`
- Email greeting preference: Friendly manner
- Email body preference: Include context

**Function:**
- `get_user_preferences()`: Returns a list of user preferences as strings

### 3. **Decider** (`decider.py`)

The Decider agent is the core decision-making component. It analyzes the current state (query + facts + preferences + previous iteration results) and decides what action to take next.

**Key Features:**
- Uses Gemini 2.0 Flash for decision-making
- Returns structured responses in one of two formats:
  - `FUNCTION_CALL: function_name|input_json` - To execute a tool
  - `DONE!!` - When the task is complete
- Implements timeout handling (10 seconds)
- Processes multi-line responses to extract the function call

**Decision Process:**
1. Receives the enriched query (original + facts + preferences + iteration history)
2. Analyzes available tools from the MCP server
3. Determines the next step (function call or completion)
4. Returns a structured decision

**Function:**
- `decide(client, query, tools_description)`: Analyzes the query and available tools, returns a decision

### 4. **Action** (`action.py`)

The Action component is implemented as an MCP (Model Context Protocol) server that provides various tools for mathematical calculations and email operations.

**Available Tools:**

1. **`show_reasoning`**: Displays step-by-step reasoning process
   - Input: `{"steps": ["Step 1", "Step 2", ...]}`
   - Output: Formatted reasoning text

2. **`calculate`**: Evaluates mathematical expressions
   - Input: `{"expression": "5+10*2"}`
   - Output: Calculated result as string

3. **`verify`**: Verifies if a calculation is correct
   - Input: Expression and expected value
   - Output: Boolean result

4. **`strings_to_chars_to_int`**: Converts string characters to ASCII values
   - Input: `{"string": "INDIA"}`
   - Output: `{"result": [73, 78, 68, 73, 65]}`

5. **`int_list_to_exponential_sum`**: Calculates sum of exponentials
   - Input: `{"numbers": [73, 78, 68, 73, 65]}`
   - Output: `{"result": <sum of exp(numbers)>}`

6. **`send_email`**: Sends email via Gmail API
   - Input: `{"to_email": "...", "subject": "...", "body": "..."}`
   - Output: None (sends email)

**Additional Features:**
- Resources: Provides greeting resources
- Prompts: Includes code review and error debugging prompts

### 5. **Main Orchestrator** (`main.py`)

The main orchestrator coordinates all components and manages the execution flow.

**Key Features:**
- Establishes MCP server connection to `action.py`
- Manages iterative execution loop (max 8 iterations)
- Integrates perception, memory, and decider components
- Handles function call parsing and execution
- Implements error handling and logging
- Includes rate limiting (4 second sleep between iterations)

**Execution Flow:**

1. **Initialization:**
   - Loads environment variables (GEMINI_API_KEY)
   - Initializes Gemini client
   - Establishes MCP server connection
   - Retrieves available tools

2. **Query Processing:**
   - Extracts facts using Perception agent
   - Retrieves user preferences from Memory
   - Enriches the original query with facts and preferences

3. **Iterative Execution Loop:**
   ```
   For each iteration (max 8):
     a. Call Decider with current state
     b. Parse response:
        - If FUNCTION_CALL: Execute tool via MCP
        - If DONE!!: Exit loop
     c. Store iteration result
     d. Update query with iteration history
     e. Sleep 4 seconds (rate limiting)
   ```

4. **Result Handling:**
   - Collects results from each iteration
   - Formats and logs execution results
   - Handles errors gracefully

## Prerequisites

- Python 3.13 or higher
- `uv` package manager
- Google Gemini API key
- Gmail API credentials (for email functionality)

## Installation

1. **Clone the repository** (if applicable)

2. **Install dependencies using uv:**
   ```bash
   uv sync
   ```

3. **Set up environment variables:**
   Create a `.env` file in the project root:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Set up Gmail API credentials** (for email functionality):
   - Place your Gmail API credentials file at: `./.gmail-mcp/credentials.json`
   - The token will be automatically generated and stored at: `./.gmail-mcp/token.json`
   - On first run, you'll be prompted to authorize the application

## Running the System

To run the system, use the following command:

```bash
uv run main.py
```

This command will:
1. Use `uv` to manage the Python environment and dependencies
2. Execute `main.py` which orchestrates the entire multi-agent system
3. Process the hardcoded user query (can be modified in `main.py`)

## Example Query

The system currently processes this example query:

```
Find the ASCII values of characters in INDIA and then calculate the sum of exponentials of those values. Once you have the answer, send an email to user's email address with subject 'Sending MCP email by Gemini' and with body with your final answer
```

**Expected Execution Flow:**
1. Perception extracts facts from the query
2. Memory provides user email and preferences
3. Decider decides to call `strings_to_chars_to_int` with "INDIA"
4. Decider receives ASCII values [73, 78, 68, 73, 65]
5. Decider calls `int_list_to_exponential_sum` with the ASCII values
6. Decider receives the exponential sum result
7. Decider calls `send_email` with the result in the body
8. Decider returns "DONE!!"
9. System completes

## Configuration

### Modifying the User Query

Edit the `user_query` variable in `main.py` (around line 163):

```python
user_query = """Your custom query here"""
```

### Adjusting Iteration Limit

Change the `max_iterations` variable in `main.py` (line 28):

```python
max_iterations = 8  # Adjust as needed
```

### Modifying User Preferences

Edit the `get_user_preferences()` function in `memory.py`:

```python
def get_user_preferences():
    return [
        "User's email address is your.email@example.com",
        "User's name is YourName",
        # Add more preferences...
    ]
```

## Project Structure

```
agents2-s6-email-multiagent-cot/
├── main.py              # Main orchestrator
├── perception.py        # Perception agent
├── memory.py            # Memory component
├── decider.py           # Decision-making agent
├── action.py            # MCP server with tools
├── pyproject.toml       # Project dependencies
├── uv.lock              # Dependency lock file
├── README.md            # This file
└── .env                 # Environment variables (create this)
```

## Dependencies

Key dependencies (managed via `pyproject.toml`):
- `google-genai`: Google Gemini AI client
- `mcp`: Model Context Protocol implementation
- `python-dotenv`: Environment variable management
- `google-api-python-client`: Gmail API client
- `google-auth`: Google authentication
- `python-pptx`: PowerPoint manipulation (for future use)

## Logging

The system uses Python's logging module with INFO level by default. Logs include:
- Connection establishment
- Agent execution steps
- Function calls and results
- Errors and exceptions

To change log level, modify the logging configuration in `main.py`:

```python
logging.basicConfig(level=logging.DEBUG)  # For more verbose output
```

## Error Handling

The system includes comprehensive error handling:
- Timeout protection for LLM calls (10 seconds)
- Graceful handling of MCP connection errors
- Function call parsing error recovery
- Iteration limit protection (max 8 iterations)

## Future Enhancements

Potential improvements:
- Persistent memory storage (database integration)
- Dynamic tool discovery
- Better error recovery mechanisms
- Support for more complex multi-step tasks
- Integration with additional MCP servers
- Enhanced logging and monitoring

## Troubleshooting

### Common Issues

1. **"GEMINI_API_KEY not found"**
   - Ensure `.env` file exists with `GEMINI_API_KEY=your_key`

2. **"MCP server connection failed"**
   - Verify `action.py` is executable
   - Check Python path in `main.py` (line 137)

3. **"Gmail API authentication error"**
   - Ensure `credentials.json` exists in `./.gmail-mcp/`
   - Delete `token.json` and re-authenticate if expired

4. **"Timeout errors"**
   - Increase timeout in `perception.py` and `decider.py` (default: 10 seconds)

## License

[Add your license information here]

## Contributing

[Add contribution guidelines if applicable]


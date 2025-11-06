# Custom-Leet: AI-Powered Coding Assistant with Coral Protocol

A sophisticated multi-agent AI system that leverages the Coral Protocol for distributed agent-to-agent communication, designed to solve LeetCode-style coding problems with intelligent algorithm analysis and complexity evaluation.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.3+-green.svg)
![LangChain](https://img.shields.io/badge/langchain-0.1+-orange.svg)

---

## Overview

Custom-Leet represents an exploration of modern artificial intelligence and distributed computing concepts. This project implements an intelligent coding assistant that operates within a multi-agent ecosystem, communicating through the Coral Protocol to solve algorithmic problems, provide detailed explanations, and perform complexity analysis.

The system bridges the gap between human programmers and algorithmic problem-solving by not only generating solutions but also explaining the thought process, analyzing time and space complexity, and suggesting optimization strategies. What makes this project unique is its implementation of agent-to-agent communication patterns, demonstrating how specialized AI agents can collaborate in a distributed environment.

### Key Capabilities

**Intelligent Problem Solving**
- Automatic algorithm generation with optimal solutions
- Time and space complexity analysis for every solution
- Multiple approach suggestions with trade-off discussions
- Natural language explanations of algorithmic concepts
- Pattern recognition across problem categories

**Multi-Agent Communication**
- Native Coral Protocol integration for agent orchestration
- Asynchronous message-passing architecture
- Thread-based conversation management
- Scalable design supporting multiple concurrent agents
- Event-driven processing with graceful error handling

**Production-Ready Features**
- Dual-mode operation: AI-powered or mock testing mode
- RESTful API with comprehensive documentation
- Automatic fallback mechanisms for reliability
- Environment-based configuration management
- High-resolution logging and diagnostics

---

## Features in Detail

### 1. Single Algorithm Analysis

When you ask Custom-Leet to solve a coding problem, it provides a comprehensive response that includes:

- **Working Code**: Production-ready implementation in Python
- **Time Complexity**: Big-O analysis with explanation
- **Space Complexity**: Memory usage evaluation
- **Algorithm Explanation**: Step-by-step walkthrough of the solution
- **Optimization Notes**: Suggestions for alternative approaches

For example, requesting the "Two Sum" problem yields not just the hash map solution, but also explains why it's O(n) versus the O(n²) brute force approach, demonstrating the fundamental trade-off between time and space.

### 2. Interactive Agent Communication

The system operates continuously, waiting for mentions from other agents in the Coral ecosystem:

- **Asynchronous Processing**: Non-blocking event loop handles multiple requests
- **Context Awareness**: Maintains conversation threads and sender information
- **Intelligent Routing**: Automatically determines appropriate response strategies
- **Error Recovery**: Graceful degradation when services are unavailable
- **Real-time Responses**: Typical response time under 10 seconds

### 3. Supported Problem Categories

The current implementation includes solutions for fundamental algorithm categories:

**Arrays & Hash Tables**
- Two Sum problem demonstrating O(n) hash map optimization
- Teaches space-time trade-offs in algorithm design

**Stack-Based Problems**
- Valid Parentheses showing stack data structure applications
- Introduces matching pairs and iterative parsing concepts

**Mathematical Algorithms**
- Palindrome Number with O(1) space complexity
- Demonstrates number manipulation without extra data structures

**Binary Search**
- Classic binary search with O(log n) time complexity
- Foundation for divide-and-conquer algorithms

---

## Installation

### Prerequisites

Before installing Custom-Leet, ensure you have:
- **Python 3.8 or later** installed on your system
- **pip** package manager
- **Git** for cloning the repository
- **Virtual environment** support (recommended)
- **OpenAI or Groq API key** (optional for AI mode)

### Quick Start Installation

**Step 1: Clone the Repository**

```bash
git clone https://github.com/raffaywatsapp/Leetcode-coralAgent.git
cd Leetcode-coralAgent
```

**Step 2: Run Automated Setup**

```bash
bash setup.sh
```

This script will:
- Create a Python virtual environment
- Install all required dependencies
- Configure the necessary packages
- Verify installation integrity

**Step 3: Configure Environment**

Edit the `.env` file to customize your installation:

```bash
# For immediate testing (no API key needed)
USE_MOCK=true

# For production with OpenAI
MODEL_API_KEY=sk-your_openai_api_key_here
MODEL_PROVIDER=openai
MODEL_NAME=gpt-4o

# For production with Groq (faster, free tier available)
MODEL_API_KEY=gsk_your_groq_api_key_here
MODEL_PROVIDER=groq
MODEL_NAME=llama-3.3-70b-versatile
```

**Step 4: Launch the Agent**

```bash
bash run-agent.sh
```

The script will:
- Start the Flask backend on port 5000
- Connect to the Coral Protocol server
- Initialize the AI agent executor
- Begin listening for agent mentions

### Manual Installation

If you prefer manual control over the installation process:

**Create Virtual Environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Install Core Dependencies**
```bash
pip install --upgrade pip
pip install python-dotenv requests flask flask-cors
```

**Install AI Components**
```bash
pip install langchain langchain-openai langchain-groq
pip install langchain-mcp-adapters  # For Coral Protocol
```

**Verify Installation**
```bash
python3 diagnose.py
```

---

## Usage Guide

### Testing the Flask Backend

Before running the full agent, verify the backend is working:

```bash
# Start Flask server
python app.py

# In another terminal, test the health endpoint
curl http://localhost:5000/api/health

# Expected response:
{
  "status": "healthy",
  "message": "Coral Protocol Custom-Leet Agent",
  "version": "1.0.0",
  "agent_name": "custom-leet",
  "coral_protocol": true,
  "mock_mode": true
}
```

### Retrieving Available Problems

```bash
curl http://localhost:5000/problems
```

This returns a JSON list of all available problems with their difficulty levels and categories.

### Generating Code Solutions

```bash
curl -X POST http://localhost:5000/generate_code \
  -H "Content-Type: application/json" \
  -d '{"prompt": "two_sum"}'
```

Response includes:
- Complete Python implementation
- Time and space complexity
- Detailed explanation
- Example usage

### Running in Agent Mode

When you run `bash run-agent.sh`, the system operates in full agent mode:

1. **Initialization Phase**: Connects to Coral Protocol server
2. **Listening Phase**: Waits for mentions from other agents
3. **Processing Phase**: Analyzes incoming requests
4. **Response Phase**: Generates and sends solutions
5. **Loop**: Returns to listening phase

---

## Architecture & Technical Design

### System Components

**Flask Backend Service**
The backend operates as a stateless microservice handling:
- Problem database management (in-memory for performance)
- API request routing and validation
- AI provider integration (OpenAI/Groq)
- Response formatting and error handling
- Health monitoring and diagnostics

**Coral Agent Core**
Implements the Model Context Protocol (MCP) for agent communication:
- SSE-based connection to Coral Protocol server
- Asynchronous message reception via `wait_for_mentions`
- Thread-aware response delivery via `send_message`
- Automatic connection recovery and fallback modes
- Mock mode for local testing without Coral Studio

**LangChain Agent Executor**
Orchestrates the AI decision-making process:
- Tool selection and invocation
- Prompt engineering for consistent outputs
- Context management across interactions
- Error handling with graceful degradation
- Multi-provider support (OpenAI, Groq, mock)

### Communication Flow

```
External Agent → Coral Protocol → wait_for_mentions() →
Agent Core → Process Request → Flask Backend →
AI Provider (or Mock) → Format Response →
send_message() → Coral Protocol → External Agent
```

### Data Flow Example

1. Agent receives mention: "Solve the two_sum problem"
2. Extract thread_id and sender_id from mention
3. Parse problem type from content
4. Call Flask backend: `POST /generate_code`
5. Backend checks local database first
6. If not found, queries AI provider
7. Format response with code + explanation
8. Send via `send_message(thread_id, sender_id, response)`
9. Return to listening state

---

## Configuration Options

### Environment Variables

**Coral Protocol Settings**
```bash
CORAL_SSE_URL=http://localhost:5555/devmode/exampleApplication/privkey/session1/sse
CORAL_AGENT_ID=custom-leet
TIMEOUT_MS=30000
```

**AI Model Configuration**
```bash
MODEL_API_KEY=your_api_key_here
MODEL_PROVIDER=openai  # or groq
MODEL_NAME=gpt-4o  # or llama-3.3-70b-versatile
MODEL_TEMPERATURE=0.1  # Lower = more consistent
MODEL_MAX_TOKENS=8000  # Maximum response length
```

**Flask Settings**
```bash
FLASK_ENV=development
FLASK_DEBUG=false
USE_MOCK=true  # true for testing, false for production
```

---

## Troubleshooting

### Common Issues

**"Cannot connect to Flask backend"**
- Ensure Flask is running: `python app.py`
- Check port 5000 is not in use by another application
- Verify firewall settings allow local connections
- Review Flask startup logs for errors

**"Coral Protocol connection failed"**
- Confirm Coral Studio is running
- Verify CORAL_SSE_URL is correct
- Check network connectivity
- Agent will fall back to mock mode automatically

**"AI model not responding"**
- Verify API key is correct and active
- Check API provider status (openai.com, groq.com)
- Ensure sufficient API credits/quota
- System will fall back to mock responses

**"Missing required packages"**
- Run: `pip install -r requirements.txt`
- Ensure virtual environment is activated
- Check Python version is 3.8 or later
- Run diagnostic: `python3 diagnose.py`

### Diagnostic Tools

**Health Check**
```bash
python3 diagnose.py
```

This tool verifies:
- Python version compatibility
- All required files present
- Environment variables loaded
- Package dependencies installed
- File structure integrity

**Manual Testing**
```bash
# Test each component independently
python app.py  # Should start Flask on port 5000
python coral-studio-agent.py  # Should connect to Coral
```

---

## Academic & Research Applications

### For Computer Science Students

Custom-Leet serves as an interactive learning platform that goes beyond static tutorials:

**Algorithm Education**: Each solution includes detailed explanations of why the algorithm works, not just what it does. Students learn to think algorithmically rather than memorizing solutions.

**Complexity Analysis**: By consistently providing Big-O analysis, students develop intuition for evaluating algorithmic efficiency—a critical skill for technical interviews and production systems.

**Pattern Recognition**: Exposure to various problem categories helps students recognize when to apply specific data structures or algorithmic techniques.

### For Researchers

**Multi-Agent Systems Study**: The project provides a working implementation of agent-to-agent communication that can be extended for research into collaborative AI systems.

**Distributed Computing Experiments**: The architecture demonstrates event-driven, message-passing concurrency models that are foundational to distributed systems research.

**AI Code Generation**: Researchers can study how large language models perform on structured programming tasks and explore prompt engineering strategies for consistent outputs.

### For Software Engineering Education

**Real-World Architecture**: The codebase demonstrates production-level patterns including microservices, RESTful APIs, error handling, logging, and configuration management.

**Testing Strategies**: The mock mode shows how to design systems that can be tested independently of external dependencies.

**Deployment Practices**: The setup scripts, diagnostic tools, and documentation illustrate professional software deployment practices.

---

## Extending the Project

### Adding New Problems

To add a new problem to the database, edit `app.py`:

```python
PROBLEMS_DB = {
    "your_problem": {
        "title": "Your Problem Title",
        "difficulty": "Easy/Medium/Hard",
        "category": "Array/Tree/Graph/etc",
        "description": "Problem description here",
        "code": """def solution():
    # Your implementation
    pass""",
        "explanation": "How the solution works",
        "time_complexity": "O(n)",
        "space_complexity": "O(1)"
    }
}
```

### Implementing Visual Features

The architecture can be extended to generate:
- Algorithm execution animations
- Complexity graphs showing performance across input sizes
- Visual data structure representations
- Step-by-step execution traces

### Multi-Language Support

The architecture can be extended to support multiple programming languages:
- Add language parameter to API requests
- Implement language-specific code generators
- Maintain separate solution databases per language
- Update prompts to request specific language syntax

---

## Performance & Scalability

### Current Performance Metrics

**Response Times**
- Cached solutions: < 2 seconds
- AI-generated solutions: 3-10 seconds
- Mock responses: < 1 second

**Resource Usage**
- Flask backend: ~100MB RAM
- Coral agent: ~150-200MB RAM
- Disk space: < 50MB total

**Throughput**
- Supports multiple concurrent requests
- Thread-safe operation
- Stateless design enables horizontal scaling

### Scaling Strategies

**Horizontal Scaling**: Deploy multiple agent instances connected to the same Coral server. Each instance can handle independent conversations simultaneously.

**Database Optimization**: Migrate from in-memory storage to Redis or PostgreSQL for persistent, shared problem database across instances.

**Caching Layer**: Implement Redis caching for AI responses to reduce API calls and improve response times for repeated queries.

**Load Balancing**: Use nginx or similar to distribute Flask backend requests across multiple instances.

---

## Contributing

Contributions are welcome! This project is designed to be extensible and educational. Areas where contributions would be particularly valuable:

**Problem Database Expansion**
- Add more LeetCode problems across all difficulty levels
- Include problems from Codeforces, HackerRank, etc.
- Provide multiple solutions showing different approaches

**Documentation Improvements**
- Additional usage examples
- Video tutorials
- Architecture deep-dives
- Performance optimization guides

**Feature Enhancements**
- Visual algorithm animations
- Multi-language code generation
- Automated testing framework
- Code complexity benchmarking

**Research Extensions**
- Multi-agent collaboration experiments
- Alternative AI model comparisons
- Prompt engineering optimization studies
- Agent communication pattern analysis

### Development Workflow

```bash
# Fork and clone the repository
git clone https://github.com/raffaywatsapp/Leetcode-coralAgent.git

# Create feature branch
git checkout -b feature/your-feature-name

# Make changes and test
bash run-agent.sh

# Run diagnostics
python3 diagnose.py

# Commit and push
git commit -m "feat: description of your feature"
git push origin feature/your-feature-name

# Submit pull request
```

---

## Version History

**v1.0.0** (Initial Release)
- Core agent functionality with Coral Protocol integration
- Flask backend with 4 fundamental algorithms
- LangChain agent executor with GPT-4 and Groq support
- Mock mode for testing without API keys
- Comprehensive documentation and setup scripts
- Diagnostic tools for troubleshooting

---

## Acknowledgments

Special thanks to:
- **Coral Protocol Team** for the innovative agent communication framework
- **LangChain Community** for comprehensive AI agent development tools
- **OpenAI** for GPT-4 and advanced language models
- **Groq** for high-performance open-source model inference
- **LeetCode** for inspiring the problem-solving approach

---

## Contact & Support

**Developer**: Raffay  
**GitHub**: [@raffaywatsapp](https://github.com/raffaywatsapp)

### Getting Help

For questions, issues, or feature requests:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review [existing issues](https://github.com/raffaywatsapp/Leetcode-coralAgent/issues)
3. Open a new issue with:
   - Detailed description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version)
   - Relevant logs or error messages

### Academic Collaboration

For research collaboration or academic discussions about multi-agent systems, distributed computing, or AI-powered code generation, please reach out via GitHub issues or discussions.

---

## Project Significance

This project demonstrates practical application of advanced computer science concepts:

**Technical Mastery**: Multi-threaded asynchronous Python applications, distributed systems architecture, RESTful API design, and AI model integration.

**Research Foundation**: Provides a working platform for studying agent communication patterns, AI code generation effectiveness, and distributed computing paradigms.

**Educational Value**: Serves as both a learning tool for algorithms and a teaching resource for modern software architecture.

**Innovation**: Combines cutting-edge AI with distributed agent systems, exploring the frontier of collaborative artificial intelligence.

Perfect for demonstrating technical capability in scholarship applications, graduate school portfolios, or research project proposals.

---

<div align="center">

**⭐ Star this repository if you find it useful for your research or learning! ⭐**

*Built with dedication to advancing multi-agent AI systems and computer science education*

</div>

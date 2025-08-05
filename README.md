# Google Ads AI Agent

A **flawless** AI agent with **Model Context Protocol**, **Application Programming Interface**, **CopilotKit integration**, and **Agent-User Interaction Protocol** for comprehensive Google Ads management.

## 🚀 Features

### ✅ Flawless Operation
- Comprehensive error handling and logging
- State management with clear status tracking
- Graceful degradation when services are unavailable
- Robust authentication flow with token refresh
- Detailed logging for debugging and monitoring

### 🧠 Model Context Protocol
- **Session Management**: Maintains conversation context across interactions
- **User Context**: Tracks user-specific data and preferences
- **Conversation History**: Stores complete interaction history
- **Context Summarization**: Provides context summaries for model input
- **Task Tracking**: Monitors current tasks and their progress

### 🔌 Application Programming Interface
- **Google Ads API Integration**: Full access to Google Ads services
- **Campaign Management**: View and manage advertising campaigns
- **Ad Group Operations**: Handle ad group creation and modification
- **Keyword Management**: Manage keywords and their performance
- **Authentication**: Secure OAuth2 flow with token management

### 🤖 CopilotKit Integration
- **Seamless Integration**: Optional CopilotKit support for enhanced AI capabilities
- **Configurable**: Environment-based configuration
- **Fallback Support**: Graceful operation when CopilotKit is unavailable
- **API Key Management**: Secure API key handling

### 👥 Agent-User Interaction Protocol
- **Interaction Recording**: Complete audit trail of all user interactions
- **Success Tracking**: Monitor interaction success rates
- **Metadata Storage**: Rich metadata for each interaction
- **History Management**: Access to complete interaction history
- **Analytics Ready**: Structured data for performance analysis

## 📋 Requirements

- Python 3.8+
- Google Ads API credentials
- Optional: CopilotKit API key

## 🛠️ Installation

1. **Clone or download the agent files**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Google Ads API credentials**:
   - Download `credentials.json` from Google Cloud Console
   - Place it in the project directory
   - Or specify the path in the agent configuration

4. **Optional: Set up CopilotKit**:
   ```bash
   export COPILOTKIT_API_KEY="your_api_key"
   export COPILOTKIT_BASE_URL="your_base_url"
   ```

## 🚀 Quick Start

```python
import asyncio
from google_ads_ai_agent import GoogleAdsAIAgent

async def main():
    # Initialize the agent
    agent = GoogleAdsAIAgent()
    
    # Process user requests
    session_id = "user_session_123"
    user_id = "user_456"
    
    # Get help
    response = await agent.process_user_request("help", session_id, user_id)
    print(response)
    
    # Authenticate (requires credentials.json)
    response = await agent.process_user_request("authenticate", session_id, user_id)
    print(response)
    
    # View campaigns
    response = await agent.process_user_request("show my campaigns", session_id, user_id)
    print(response)

if __name__ == "__main__":
    asyncio.run(main())
```

## 📖 Usage Examples

### Basic Operations

```python
# Initialize agent
agent = GoogleAdsAIAgent()

# Get help
response = await agent.process_user_request("help", session_id, user_id)

# Authenticate with Google Ads
response = await agent.process_user_request("authenticate", session_id, user_id)

# View campaigns
response = await agent.process_user_request("show campaigns", session_id, user_id)

# View ad groups
response = await agent.process_user_request("show ad groups", session_id, user_id)

# View keywords
response = await agent.process_user_request("show keywords", session_id, user_id)
```

### Advanced Features

```python
# Check agent status
status = agent.get_agent_status()
print(f"Agent State: {status['state']}")
print(f"Authenticated: {status['authenticated']}")

# Get interaction history
history = agent.get_interaction_history()
for interaction in history:
    print(f"Interaction: {interaction['interaction_id']}")
    print(f"Success: {interaction['success']}")

# Access context information
if agent.context:
    context_summary = agent.context.get_context_summary()
    print(f"Session: {context_summary['session_id']}")
    print(f"Message Count: {context_summary['message_count']}")
```

## 🔧 Configuration

### Environment Variables

```bash
# CopilotKit Configuration (Optional)
COPILOTKIT_API_KEY=your_api_key_here
COPILOTKIT_BASE_URL=your_base_url_here

# Google Ads Configuration
GOOGLE_ADS_CREDENTIALS_PATH=path/to/credentials.json
```

### Agent Configuration

```python
config = {
    "credentials_path": "custom_credentials.json",
    "log_level": "INFO",
    "max_retries": 3,
    "timeout": 30
}

agent = GoogleAdsAIAgent(config)
```

## 📊 Agent Capabilities

### Supported Commands

| Command | Description | Example |
|---------|-------------|---------|
| `help` | Get help and available commands | "help" |
| `authenticate` | Connect to Google Ads API | "authenticate" |
| `show campaigns` | List all campaigns | "show my campaigns" |
| `show ad groups` | List ad groups for a campaign | "show ad groups" |
| `show keywords` | List keywords for an ad group | "show keywords" |

### API Operations

- **Campaign Management**: View campaign details, status, and performance
- **Ad Group Operations**: Manage ad groups within campaigns
- **Keyword Management**: View and analyze keyword performance
- **Authentication**: Secure OAuth2 authentication flow

## 🔒 Security Features

- **OAuth2 Authentication**: Secure Google Ads API access
- **Token Management**: Automatic token refresh and storage
- **Credential Protection**: Secure handling of API credentials
- **Session Isolation**: Separate contexts for different users/sessions

## 📈 Monitoring and Logging

The agent provides comprehensive logging:

- **File Logging**: All interactions logged to `google_ads_agent.log`
- **Console Output**: Real-time status updates
- **Error Tracking**: Detailed error logging with stack traces
- **Performance Metrics**: Interaction success rates and timing

## 🧪 Testing

Run the included demo:

```bash
python google_ads_ai_agent.py
```

This will demonstrate:
- Agent initialization
- Help system
- Authentication flow (requires credentials)
- Status reporting

## 🤝 Contributing

The agent is designed with extensibility in mind:

1. **Add New Commands**: Extend the `_analyze_intent` method
2. **New API Operations**: Add methods to `GoogleAdsAPI` class
3. **Enhanced Context**: Extend `ModelContext` with new data types
4. **Custom Interactions**: Modify `AgentUserInteraction` for specific needs

## 📄 License

This project is provided as-is for educational and development purposes.

## 🆘 Support

For issues or questions:
1. Check the logs in `google_ads_agent.log`
2. Verify your Google Ads API credentials
3. Ensure all dependencies are installed
4. Check the agent status with `get_agent_status()`

---

**Note**: This AI agent requires proper Google Ads API credentials to function fully. The authentication flow will guide you through the setup process.

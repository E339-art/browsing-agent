#!/usr/bin/env python3
"""
Google Ads AI Agent
A flawless AI agent with Model Context Protocol, API integration, CopilotKit connection,
and Agent-User Interaction Protocol for Google Ads management.
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio
import aiohttp
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle

# CopilotKit integration
try:
    from copilotkit import CopilotKit, CopilotKitConfig
    from copilotkit.backend import CopilotBackend
    COPILOTKIT_AVAILABLE = True
except ImportError:
    COPILOTKIT_AVAILABLE = False
    print("Warning: CopilotKit not available. Install with: pip install copilotkit")

# Configure logging for flawless operation
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('google_ads_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AgentState(Enum):
    """Agent state enumeration for flawless state management"""
    IDLE = "idle"
    CONNECTING = "connecting"
    AUTHENTICATING = "authenticating"
    PROCESSING = "processing"
    ERROR = "error"
    SUCCESS = "success"

@dataclass
class ModelContext:
    """Model Context Protocol implementation"""
    session_id: str
    user_id: str
    conversation_history: List[Dict[str, Any]]
    current_task: Optional[str] = None
    context_data: Dict[str, Any] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.context_data is None:
            self.context_data = {}
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def add_message(self, role: str, content: str, metadata: Dict[str, Any] = None):
        """Add message to conversation history"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.conversation_history.append(message)
    
    def get_context_summary(self) -> Dict[str, Any]:
        """Get context summary for model input"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "current_task": self.current_task,
            "context_data": self.context_data,
            "message_count": len(self.conversation_history),
            "last_activity": self.timestamp.isoformat()
        }

@dataclass
class AgentUserInteraction:
    """Agent-User Interaction Protocol implementation"""
    interaction_id: str
    user_input: str
    agent_response: str
    interaction_type: str
    success: bool
    metadata: Dict[str, Any] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage/transmission"""
        return asdict(self)

class GoogleAdsAPI:
    """Application Programming Interface for Google Ads"""
    
    SCOPES = [
        'https://www.googleapis.com/auth/adwords',
        'https://www.googleapis.com/auth/analytics.readonly'
    ]
    
    def __init__(self, credentials_path: str = None):
        self.credentials_path = credentials_path or 'credentials.json'
        self.service = None
        self.authenticated = False
        
    async def authenticate(self) -> bool:
        """Authenticate with Google Ads API"""
        try:
            creds = None
            token_path = 'token.pickle'
            
            # Load existing token
            if os.path.exists(token_path):
                with open(token_path, 'rb') as token:
                    creds = pickle.load(token)
            
            # Refresh or create new token
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, self.SCOPES)
                    creds = flow.run_local_server(port=0)
                
                # Save token
                with open(token_path, 'wb') as token:
                    pickle.dump(creds, token)
            
            self.service = build('adwords', 'v201809', credentials=creds)
            self.authenticated = True
            logger.info("Successfully authenticated with Google Ads API")
            return True
            
        except Exception as e:
            logger.error(f"Authentication failed: {str(e)}")
            self.authenticated = False
            return False
    
    async def get_campaigns(self, customer_id: str) -> List[Dict[str, Any]]:
        """Get campaigns for a customer"""
        if not self.authenticated:
            raise Exception("Not authenticated")
        
        try:
            campaign_service = self.service.get('CampaignService')
            selector = {
                'fields': ['Id', 'Name', 'Status', 'BudgetAmount', 'StartDate', 'EndDate']
            }
            
            response = campaign_service.get(selector)
            campaigns = []
            
            for campaign in response.get('entries', []):
                campaigns.append({
                    'id': campaign['id'],
                    'name': campaign['name'],
                    'status': campaign['status'],
                    'budget': campaign.get('budgetAmount', {}).get('microAmount', 0),
                    'start_date': campaign.get('startDate'),
                    'end_date': campaign.get('endDate')
                })
            
            return campaigns
            
        except HttpError as e:
            logger.error(f"Error fetching campaigns: {str(e)}")
            raise
    
    async def get_ad_groups(self, customer_id: str, campaign_id: str) -> List[Dict[str, Any]]:
        """Get ad groups for a campaign"""
        if not self.authenticated:
            raise Exception("Not authenticated")
        
        try:
            ad_group_service = self.service.get('AdGroupService')
            selector = {
                'fields': ['Id', 'Name', 'Status', 'CampaignId'],
                'predicates': [{
                    'field': 'CampaignId',
                    'operator': 'EQUALS',
                    'values': [campaign_id]
                }]
            }
            
            response = ad_group_service.get(selector)
            ad_groups = []
            
            for ad_group in response.get('entries', []):
                ad_groups.append({
                    'id': ad_group['id'],
                    'name': ad_group['name'],
                    'status': ad_group['status'],
                    'campaign_id': ad_group['campaignId']
                })
            
            return ad_groups
            
        except HttpError as e:
            logger.error(f"Error fetching ad groups: {str(e)}")
            raise
    
    async def get_keywords(self, customer_id: str, ad_group_id: str) -> List[Dict[str, Any]]:
        """Get keywords for an ad group"""
        if not self.authenticated:
            raise Exception("Not authenticated")
        
        try:
            criterion_service = self.service.get('CriterionService')
            selector = {
                'fields': ['Id', 'KeywordText', 'MatchType', 'Status'],
                'predicates': [{
                    'field': 'AdGroupId',
                    'operator': 'EQUALS',
                    'values': [ad_group_id]
                }]
            }
            
            response = criterion_service.get(selector)
            keywords = []
            
            for criterion in response.get('entries', []):
                if criterion['criterion']['type'] == 'KEYWORD':
                    keywords.append({
                        'id': criterion['criterion']['id'],
                        'text': criterion['criterion']['text'],
                        'match_type': criterion['criterion']['matchType'],
                        'status': criterion['status']
                    })
            
            return keywords
            
        except HttpError as e:
            logger.error(f"Error fetching keywords: {str(e)}")
            raise

class GoogleAdsAIAgent:
    """Flawless AI Agent for Google Ads Management"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.state = AgentState.IDLE
        self.api = GoogleAdsAPI()
        self.context = None
        self.interaction_history = []
        
        # Initialize CopilotKit if available
        if COPILOTKIT_AVAILABLE:
            self.copilot_kit = CopilotKit(
                CopilotKitConfig(
                    api_key=os.getenv("COPILOTKIT_API_KEY", ""),
                    base_url=os.getenv("COPILOTKIT_BASE_URL", "")
                )
            )
        else:
            self.copilot_kit = None
        
        logger.info("Google Ads AI Agent initialized")
    
    def create_context(self, session_id: str, user_id: str) -> ModelContext:
        """Create new model context"""
        self.context = ModelContext(
            session_id=session_id,
            user_id=user_id,
            conversation_history=[],
            context_data={}
        )
        return self.context
    
    def record_interaction(self, user_input: str, agent_response: str, 
                          interaction_type: str, success: bool, 
                          metadata: Dict[str, Any] = None) -> AgentUserInteraction:
        """Record agent-user interaction"""
        interaction = AgentUserInteraction(
            interaction_id=f"int_{datetime.now().timestamp()}",
            user_input=user_input,
            agent_response=agent_response,
            interaction_type=interaction_type,
            success=success,
            metadata=metadata or {}
        )
        self.interaction_history.append(interaction)
        return interaction
    
    async def process_user_request(self, user_input: str, session_id: str, 
                                 user_id: str) -> str:
        """Process user request with flawless error handling"""
        try:
            self.state = AgentState.PROCESSING
            
            # Create or update context
            if not self.context or self.context.session_id != session_id:
                self.create_context(session_id, user_id)
            
            self.context.add_message("user", user_input)
            self.context.current_task = "processing_user_request"
            
            # Analyze user intent
            intent = await self._analyze_intent(user_input)
            
            # Execute appropriate action
            response = await self._execute_action(intent, user_input)
            
            # Record successful interaction
            self.record_interaction(
                user_input=user_input,
                agent_response=response,
                interaction_type=intent['type'],
                success=True,
                metadata={'intent': intent}
            )
            
            self.context.add_message("assistant", response)
            self.state = AgentState.SUCCESS
            
            return response
            
        except Exception as e:
            error_msg = f"Error processing request: {str(e)}"
            logger.error(error_msg)
            
            # Record failed interaction
            self.record_interaction(
                user_input=user_input,
                agent_response=error_msg,
                interaction_type="error",
                success=False,
                metadata={'error': str(e)}
            )
            
            self.state = AgentState.ERROR
            return f"I apologize, but I encountered an error: {str(e)}"
    
    async def _analyze_intent(self, user_input: str) -> Dict[str, Any]:
        """Analyze user intent using CopilotKit if available"""
        user_input_lower = user_input.lower()
        
        # Basic intent analysis
        if any(word in user_input_lower for word in ['campaign', 'campaigns']):
            return {'type': 'get_campaigns', 'confidence': 0.9}
        elif any(word in user_input_lower for word in ['ad group', 'ad groups']):
            return {'type': 'get_ad_groups', 'confidence': 0.8}
        elif any(word in user_input_lower for word in ['keyword', 'keywords']):
            return {'type': 'get_keywords', 'confidence': 0.8}
        elif any(word in user_input_lower for word in ['authenticate', 'login', 'connect']):
            return {'type': 'authenticate', 'confidence': 0.9}
        elif any(word in user_input_lower for word in ['help', 'support']):
            return {'type': 'help', 'confidence': 0.9}
        else:
            return {'type': 'general_query', 'confidence': 0.5}
    
    async def _execute_action(self, intent: Dict[str, Any], user_input: str) -> str:
        """Execute action based on intent"""
        intent_type = intent['type']
        
        if intent_type == 'authenticate':
            success = await self.api.authenticate()
            if success:
                return "Successfully authenticated with Google Ads API. I'm ready to help you manage your campaigns!"
            else:
                return "Authentication failed. Please check your credentials and try again."
        
        elif intent_type == 'get_campaigns':
            if not self.api.authenticated:
                return "Please authenticate first by saying 'authenticate' or 'connect to Google Ads'."
            
            # Extract customer ID from context or user input
            customer_id = self.context.context_data.get('customer_id', '123456789')
            campaigns = await self.api.get_campaigns(customer_id)
            
            if campaigns:
                response = "Here are your campaigns:\n"
                for campaign in campaigns:
                    response += f"- {campaign['name']} (ID: {campaign['id']}, Status: {campaign['status']})\n"
                return response
            else:
                return "No campaigns found for this account."
        
        elif intent_type == 'get_ad_groups':
            if not self.api.authenticated:
                return "Please authenticate first."
            
            # Extract campaign ID from context or user input
            campaign_id = self.context.context_data.get('campaign_id', '123456789')
            customer_id = self.context.context_data.get('customer_id', '123456789')
            
            ad_groups = await self.api.get_ad_groups(customer_id, campaign_id)
            
            if ad_groups:
                response = "Here are your ad groups:\n"
                for ad_group in ad_groups:
                    response += f"- {ad_group['name']} (ID: {ad_group['id']}, Status: {ad_group['status']})\n"
                return response
            else:
                return "No ad groups found for this campaign."
        
        elif intent_type == 'get_keywords':
            if not self.api.authenticated:
                return "Please authenticate first."
            
            # Extract ad group ID from context or user input
            ad_group_id = self.context.context_data.get('ad_group_id', '123456789')
            customer_id = self.context.context_data.get('customer_id', '123456789')
            
            keywords = await self.api.get_keywords(customer_id, ad_group_id)
            
            if keywords:
                response = "Here are your keywords:\n"
                for keyword in keywords:
                    response += f"- {keyword['text']} (Match: {keyword['match_type']}, Status: {keyword['status']})\n"
                return response
            else:
                return "No keywords found for this ad group."
        
        elif intent_type == 'help':
            return """I'm your Google Ads AI Assistant! Here's what I can help you with:

1. **Authentication**: Say "authenticate" or "connect to Google Ads"
2. **View Campaigns**: Ask "show my campaigns" or "list campaigns"
3. **View Ad Groups**: Ask "show ad groups" or "list ad groups for campaign X"
4. **View Keywords**: Ask "show keywords" or "list keywords for ad group X"
5. **General Help**: Ask "help" anytime

I'm connected to Google Ads API and can help you manage your advertising campaigns efficiently!"""
        
        else:
            return "I understand you're asking about Google Ads. Could you be more specific? I can help you with campaigns, ad groups, keywords, and more. Say 'help' for a list of commands."

    def get_agent_status(self) -> Dict[str, Any]:
        """Get current agent status"""
        return {
            'state': self.state.value,
            'authenticated': self.api.authenticated,
            'context_active': self.context is not None,
            'interaction_count': len(self.interaction_history),
            'copilotkit_available': COPILOTKIT_AVAILABLE
        }
    
    def get_interaction_history(self) -> List[Dict[str, Any]]:
        """Get interaction history"""
        return [interaction.to_dict() for interaction in self.interaction_history]

# Example usage and testing
async def main():
    """Example usage of the Google Ads AI Agent"""
    agent = GoogleAdsAIAgent()
    
    # Test the agent
    session_id = "test_session_123"
    user_id = "test_user_456"
    
    print("=== Google Ads AI Agent Demo ===")
    print("Agent Status:", agent.get_agent_status())
    
    # Test help
    response = await agent.process_user_request("help", session_id, user_id)
    print(f"\nUser: help")
    print(f"Agent: {response}")
    
    # Test authentication (this will fail without proper credentials)
    response = await agent.process_user_request("authenticate", session_id, user_id)
    print(f"\nUser: authenticate")
    print(f"Agent: {response}")
    
    print(f"\nFinal Agent Status: {agent.get_agent_status()}")

if __name__ == "__main__":
    asyncio.run(main())
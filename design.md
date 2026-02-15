# KrishiMitra - Design Document

## Overview

KrishiMitra is a cloud-native, AI-powered agricultural advisory system built on AWS infrastructure. The system uses Amazon Bedrock Agent Core to implement agentic AI that helps Indian farmers make informed decisions. The architecture combines computer vision (Rekognition), speech processing (Transcribe/Polly), and intelligent orchestration through Claude 3 models with custom tools for weather, market intelligence, and crop health analysis.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Mobile Application                        │
│  (React Native - Android/iOS with Offline Support)              │
└───────────────┬─────────────────────────────────────────────────┘
                │
                │ HTTPS/REST API
                │
┌───────────────▼─────────────────────────────────────────────────┐
│                     API Gateway                                 │
└───────────────┬─────────────────────────────────────────────────┘
                │
    ┌───────────┴───────────┬──────────────┬──────────────┐
    │                       │              │              │
┌───▼────────┐   ┌─────────▼──────┐  ┌───▼──────────────────────┐
│  Image     │   │  Voice         │  │  Agent Orchestrator      │
│  Upload    │   │  Processing    │  │  (Lambda + Bedrock)      │
│  Service   │   │  Service       │  │  - Tool Selection        │
│  (Lambda)  │   │  (Lambda)      │  │  - Context Management    │
└───┬────────┘   └─────────┬──────┘  │  - Response Generation   │
    │                      │          └───┬──────────────────────┘
    │                      │              │
    │                      │              │ Invokes Tools
    │                      │              │
    │                      │         ┌────┴─────┬─────────┬──────┐
    │                      │         │          │         │      │
    │                      │    ┌────▼────┐ ┌──▼────┐ ┌──▼────┐ │
    │                      │    │ Weather │ │Market │ │ Crop  │ │
    │                      │    │ Tool    │ │Tool   │ │Analyst│ │
    │                      │    │(Lambda) │ │(Lambda│ │Tool   │ │
    │                      │    │         │ │)      │ │(Lambda│ │
    │                      │    └─────────┘ └───────┘ └───────┘ │
    │                      │                                     │
    │ ┌────────────────────┴─────────────────────────────────────┘
    │ │                           │
┌───▼─▼──────────┐    ┌───────────▼────────┐
│  AWS AI        │    │  Data Storage      │
│  Services:     │    │  - DynamoDB        │
│  - Rekognition │    │  - S3              │
│  - Transcribe  │    │  - Aurora          │
│  - Polly       │    │  - Knowledge Bases │
│  - Bedrock     │    │  - OpenSearch      │
│    (Claude 3)  │    │  - ElastiCache     │
└────────────────┘    └────────────────────┘
```

### Technology Stack

**Frontend:**
- React Native for cross-platform mobile development
- Redux for state management
- AsyncStorage for offline data caching

**Backend:**
- AWS Lambda (Node.js 18.x / Python 3.12) for serverless compute
- Amazon API Gateway for REST API management
- AWS WAF for security and rate limiting

**AI/ML Services:**
- Amazon Bedrock Agent Core with Claude 3 Sonnet/Haiku for agentic reasoning
- Amazon Bedrock Knowledge Bases for agricultural knowledge retrieval
- Amazon Rekognition Custom Labels for crop disease/pest detection
- Amazon Transcribe for speech-to-text (12+ Indian languages)
- Amazon Polly for text-to-speech (Neural voices)

**Data Storage:**
- Amazon DynamoDB for user profiles, sessions, and query history
- Amazon S3 for image storage and knowledge base documents
- Amazon Aurora PostgreSQL for market data and analytics
- Amazon OpenSearch Serverless for Knowledge Bases vector storage
- Amazon ElastiCache (Redis) for caching

## Components and Interfaces

### 1. Agent Orchestrator - Core AI Engine

**Purpose:** Implements agentic AI using Amazon Bedrock Agent Core

**Implementation:** Lambda function using Bedrock Agent Core APIs for orchestration

**Key Features:**
- Programmatic agent orchestration with full control
- Custom tool execution logic
- Knowledge Base integration via Retrieve API
- Session state management in DynamoDB
- Multi-language support

**Orchestration Flow:**
```python
import boto3
import json

bedrock_agent_runtime = boto3.client('bedrock-agent-runtime')

def orchestrate_agent(user_message, session_id, user_context):
    # Load session
    session = load_session(session_id)
    
    # Invoke Agent Core
    response = bedrock_agent_runtime.invoke_inline_agent(
        foundationModel="anthropic.claude-3-sonnet-20240229-v1:0",
        instruction="""
You are KrishiMitra, an AI agricultural advisor helping Indian farmers.
Provide practical, actionable advice considering location, crops, and season.
""",
        inputText=user_message,
        sessionState={
            "sessionAttributes": user_context,
            "knowledgeBaseConfigurations": [{
                "knowledgeBaseId": KB_ID,
                "retrievalConfiguration": {
                    "vectorSearchConfiguration": {"numberOfResults": 5}
                }
            }]
        },
        actionGroups=[{
            "actionGroupName": "FarmingTools",
            "actionGroupExecutor": {"customControl": "RETURN_CONTROL"},
            "functionSchema": {
                "functions": [
                    {
                        "name": "get_weather_forecast",
                        "description": "Get weather forecast and farming recommendations",
                        "parameters": {
                            "latitude": {"type": "number", "required": True},
                            "longitude": {"type": "number", "required": True},
                            "days": {"type": "integer", "default": 7}
                        }
                    },
                    {
                        "name": "get_market_prices",
                        "description": "Get current market prices and trends",
                        "parameters": {
                            "crop_name": {"type": "string", "required": True},
                            "state": {"type": "string"},
                            "district": {"type": "string"}
                        }
                    },
                    {
                        "name": "analyze_crop_health",
                        "description": "Analyze crop image for diseases and pests",
                        "parameters": {
                            "image_s3_key": {"type": "string", "required": True},
                            "crop_type": {"type": "string"}
                        }
                    }
                ]
            }
        }]
    )
    
    # Process streaming response
    final_response = ""
    for event in response['completion']:
        if 'chunk' in event:
            final_response += event['chunk']['bytes'].decode('utf-8')
        elif 'returnControl' in event:
            # Execute tool and continue
            tool_result = execute_tool(event['returnControl'])
            # Resume with tool result
            response = bedrock_agent_runtime.invoke_inline_agent(
                foundationModel="anthropic.claude-3-sonnet-20240229-v1:0",
                instruction=instruction,
                inputText=json.dumps(tool_result),
                sessionState=session_state,
                actionGroups=action_groups
            )
    
    save_session(session_id, final_response, user_context)
    return final_response

def execute_tool(return_control):
    """Execute tool based on return control event"""
    invocation_inputs = return_control['invocationInputs']
    for func_input in invocation_inputs:
        if 'functionInvocationInput' in func_input:
            func = func_input['functionInvocationInput']
            func_name = func['function']
            params = func['parameters']
            
            if func_name == "get_weather_forecast":
                return invoke_lambda("weather-tool", params)
            elif func_name == "get_market_prices":
                return invoke_lambda("market-tool", params)
            elif func_name == "analyze_crop_health":
                return invoke_lambda("crop-analyst-tool", params)
```sponse += chunk['bytes'].decode('utf-8')
    
    return final_response
```

### 2. Tool Lambda Functions

**Weather Tool (weather-tool)**
- Fetches weather data from IMD API or OpenWeatherMap
- Generates farming recommendations based on forecast
- Returns structured weather data and alerts

**Market Tool (market-tool)**
- Queries Aurora PostgreSQL for market prices
- Analyzes price trends using statistical methods
- Returns current prices, historical data, and recommendations

**Crop Analyst Tool (crop-analyst-tool)**
- Invokes Rekognition Custom Labels for disease detection
- Queries Knowledge Base for treatment recommendations
- Returns detections, severity, and treatment steps

### 3. Knowledge Base Integration

**Configuration:**
- Data Source: S3 bucket with agricultural PDFs
- Embedding Model: Amazon Titan Embeddings G1
- Vector Store: OpenSearch Serverless
- Chunking: 300 tokens with 20% overlap
- Integration: Automatically queried by Bedrock Agent when needed

**Knowledge Base is natively integrated with the agent and automatically invoked when agricultural knowledge is required. No manual query implementation needed.**

### 4. Voice Processing Service

**Workflow:**
1. Receive audio from mobile app
2. Invoke Transcribe for speech-to-text
3. Send transcribed text to Agent Orchestrator
4. Receive response from agent
5. Invoke Polly for text-to-speech
6. Return audio response

**Supported Languages:** Hindi, Tamil, Telugu, Kannada, Bengali, Marathi, Gujarati, Malayalam, Punjabi, Odia, Assamese, English

### 5. Mobile Application

**Key Features:**
- Camera integration for crop images
- Voice recording and playback
- Offline mode with local caching
- Multi-language UI
- Push notifications

**API Endpoints:**
```
POST   /v1/auth/register
POST   /v1/auth/login
POST   /v1/agent/chat
POST   /v1/agent/voice
POST   /v1/images/upload
GET    /v1/user/history
DELETE /v1/user/account
```

## Data Models

### DynamoDB Tables

**1. Users**
- PK: userId
- Attributes: phoneNumber, name, location, crops, language

**2. AgentSessions**
- PK: sessionId
- SK: timestamp
- Attributes: userId, messages, context, ttl (30 min)

**3. CropAnalyses**
- PK: userId
- SK: timestamp
- Attributes: analysisId, imageUrl, detections, recommendations

### Aurora PostgreSQL

**MarketPrices Table:**
```sql
CREATE TABLE market_prices (
  id SERIAL PRIMARY KEY,
  crop_name VARCHAR(100),
  market_name VARCHAR(200),
  state VARCHAR(50),
  price_per_quintal DECIMAL(10,2),
  recorded_date DATE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_crop_date ON market_prices(crop_name, recorded_date);
```

**WeatherData Table:**
```sql
CREATE TABLE weather_data (
  id SERIAL PRIMARY KEY,
  location_id VARCHAR(50),
  temperature DECIMAL(5,2),
  humidity DECIMAL(5,2),
  rainfall DECIMAL(7,2),
  forecast_date DATE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### S3 Structure

```
krishi-mitra-bucket/
├── crops/{userId}/{year}/{month}/{analysisId}.jpg
├── voice/{userId}/{queryId}.mp3
├── knowledge-base/
│   ├── crop-guides/*.pdf
│   ├── pest-management/*.pdf
│   └── organic-farming/*.pdf
└── models/rekognition-custom-labels/
```

## Error Handling

**Error Response Format:**
```json
{
  "error": {
    "code": "string",
    "message": "string",
    "requestId": "string"
  }
}
```

**Retry Strategy:**
- Exponential backoff for transient failures
- Maximum 3 retry attempts
- Circuit breaker for downstream services

## Testing Strategy

1. **Unit Tests:** Lambda functions, tool execution logic
2. **Integration Tests:** Bedrock API calls, tool invocations
3. **E2E Tests:** Complete user workflows from mobile app
4. **Performance Tests:** Load testing with 10,000 concurrent users
5. **Security Tests:** Authentication, authorization, data encryption

## Deployment

**Infrastructure as Code:** AWS CDK (TypeScript)

**CI/CD Pipeline:**
```
Code Commit → Build & Test → Deploy to Staging → Manual Approval → Deploy to Production
```

**Monitoring:**
- CloudWatch Logs for all Lambda functions
- X-Ray for distributed tracing
- CloudWatch Alarms for errors and latency

## Security

- TLS 1.3 for data in transit
- AES-256 encryption for data at rest
- IAM roles with least privilege
- JWT authentication for API Gateway
- Data residency in AWS India regions

## Scalability

- Lambda auto-scaling (up to 1,000 concurrent executions)
- DynamoDB on-demand capacity
- Aurora auto-scaling read replicas
- ElastiCache cluster mode
- CloudFront CDN for static content

## Cost Optimization

- S3 Intelligent-Tiering for automatic cost optimization
- Lambda reserved concurrency for predictable workloads
- Bedrock model selection (Haiku for simple queries, Sonnet for complex reasoning)
- Caching frequently accessed data in ElastiCache

## Future Enhancements

1. Drone integration for aerial crop monitoring
2. IoT sensor integration (soil moisture, temperature)
3. Community features (farmer forums)
4. Government scheme integration
5. Crop insurance automation
6. Supply chain connections
7. Financial services (micro-loans)
8. AR features for pest identification

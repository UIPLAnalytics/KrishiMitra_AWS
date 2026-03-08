# Krishhi Mitraa - AI-Powered Agricultural Advisory System

🌾 **Empowering Indian Farmers with AI**

Krishhi Mitraa is an intelligent agricultural advisory system built on AWS, leveraging Amazon Bedrock to provide personalized farming guidance to Indian farmers.

## 🎯 Problem Statement

Small and marginal farmers in India (86% of all farmers) face challenges in accessing timely agricultural information, leading to crop losses and reduced income. Traditional advisory services are expensive and not easily accessible.

## 💡 Solution

An AI-powered chatbot that provides:
- **Real-time crop health monitoring** with image analysis
- **Weather-based recommendations** for planting and irrigation
- **Market price intelligence** for better selling decisions
- **Expert farming advice** through conversational AI
- **Multi-language support** for accessibility

### Key Components:
- **Frontend**: HTML/CSS/JavaScript web application
- **CDN**: Amazon CloudFront for global content delivery
- **Compute**: AWS Lambda (serverless functions)
- **AI/ML**: Amazon Bedrock Agent 
- **Storage**: Amazon S3, DynamoDB
- **Knowledge Base**: Amazon Bedrock Knowledge Bases with s3 vector

## 🚀 Features

### 1. Intelligent Chat Interface
- Natural language conversations in multiple Indian languages
- Context-aware responses based on farmer's location and crops
- Powered by Amazon Bedrock Agent with Claude 3 Haiku

### 2. Crop Health Analysis
- Upload crop images for disease/pest detection
- AI-powered analysis with treatment recommendations
- Historical tracking of crop health

### 3. Weather Intelligence
- 7-day weather forecasts
- Farming recommendations based on weather patterns
- Proactive alerts for extreme weather events

### 4. Market Price Insights
- Real-time crop prices from major markets
- Price trend analysis
- Optimal selling time recommendations

### 5. Knowledge Base
- Extensive agricultural knowledge from PDFs
- RAG (Retrieval Augmented Generation) for accurate answers
- Covers crop cultivation, pest management, organic farming

## 🛠️ Technology Stack

### Frontend
- HTML5, CSS3, JavaScript
- Responsive design for desktop

### Backend
- **AWS Lambda** (Python 3.12) - Serverless compute
- **Amazon Bedrock Agent** - AI orchestration
- **Amazon Bedrock Knowledge Bases** - RAG system
- **Amazon CloudFront** - CDN
- **Amazon S3** - Static hosting & storage
- **Amazon DynamoDB** - NoSQL database
- **Amazon S3 Vector** - Vector Store

### AI/ML
- **Claude 3.7 sonnet** - Foundation model
- **Amazon Titan Embeddings** - Vector embeddings
- **Amazon Bedrock Agent** - Agentic AI with tool calling

## 📊 AWS Services Used

| Service | Purpose |
|---------|---------|
| Amazon Bedrock | AI foundation models & agent orchestration |
| AWS Lambda | Serverless compute for APIs and tools |
| Amazon CloudFront | Global CDN for low-latency access |
| Amazon S3 | Static website hosting & data storage |
| Amazon DynamoDB | User sessions & profiles |
| Amazon S3 Vector | Vector Store for knowledge base |
| AWS IAM | Security & access management |
| Amazon CloudWatch | Monitoring & logging |

## 🌍 Impact

- **Target Users**: 100 million small & marginal farmers in India
- **Expected Crop Loss Reduction**: 20-30%
- **Expected Income Increase**: 15-20%
- **Language Coverage**: 12+ Indian languages (95% of farmers)

---

**Built with ❤️ for Indian Farmers using Amazon Bedrock**

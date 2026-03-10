# Krishhi Mitraa - Project Summary

## AI-Powered Agricultural Advisory System for Indian Farmers

---

## 🎯 The Problem

**86% of Indian farmers are small and marginal farmers** who face critical challenges:

- Limited access to timely agricultural information
- Crop losses due to diseases, pests, and adverse weather
- Poor market price visibility leading to unfair selling decisions
- Language barriers preventing access to expert advice
- High cost of traditional agricultural advisory services

**Result**: Annual crop losses of 20-30% and reduced farmer income, perpetuating the cycle of poverty.

---

## 💡 Our Solution

**Krishhi Mitraa** is an intelligent, AI-powered agricultural advisory system that democratizes access to expert farming guidance through conversational AI. Built on Amazon Bedrock, it provides personalized, real-time advice to farmers in their native language.

### Key Innovation

We leverage **Amazon Bedrock Agent** to create an agentic AI system that:

- Understands farmer queries in natural language
- Dynamically invokes specialized tools (weather, market, crop analysis)
- Retrieves knowledge from agricultural documents using RAG
- Provides contextual, actionable recommendations

---

## 🚀 Core Features

### 1. **Intelligent Conversational AI**

- Natural language chat interface
- Context-aware responses based on farmer's location, crops, and season
- Multi-turn conversations with memory

### 2. **Crop Health Monitoring**

- Upload crop images for instant disease/pest detection
- AI-powered analysis with treatment recommendations
- Both chemical and organic treatment options
- Cost estimates in Indian Rupees

### 3. **Weather Intelligence**

- 7-day weather forecasts with farming recommendations
- Proactive alerts for extreme weather events
- Irrigation and planting timing suggestions
- Historical weather pattern analysis

### 4. **Market Price Insights**

- Real-time crop prices from major Indian markets
- 7-day price trend analysis
- Optimal selling time recommendations
- Nearby market comparisons with distances

### 5. **Knowledge Base (RAG)**

- Extensive agricultural knowledge from curated PDFs
- Covers crop cultivation, pest management, organic farming
- Government scheme information
- Best practices for Indian farming conditions

---

## 🏗️ Technical Architecture

### AWS Services Used

| Service                     | Purpose                         | Why Chosen                             |
| --------------------------- | ------------------------------- | -------------------------------------- |
| **Amazon Bedrock Agent**    | AI orchestration & tool calling | Agentic AI with dynamic tool selection |
| **Bedrock Knowledge Bases** | RAG system                      | Accurate, cited agricultural knowledge |
| **AWS Lambda**              | Serverless compute              | Auto-scaling, pay-per-use              |
| **Amazon CloudFront**       | Global CDN                      | Low-latency access across India        |
| **Amazon S3**               | Storage                         | Scalable, durable, cost-effective      |
| **Amazon DynamoDB**         | NoSQL database                  | Fast, serverless, auto-scaling         |
| **S3 Vectors**              | Vector store                    | Semantic search for knowledge base     |
| **Amazon Transcribe**       | Speech Recognition              | Speech-to-text conversion              |
| **Amazon Polly**            | Speech Synthesis                | Text-to-speech responses               |


**Key Design Decisions:**

- **Serverless-first**: Zero infrastructure management, auto-scaling
- **Agentic AI**: Bedrock Agent dynamically selects appropriate tools
- **RAG-powered**: Knowledge Base ensures accurate, cited responses
- **Multi-modal**: Text chat + image analysis + voice interaction using Amazon Transcribe (speech-to-text) and Amazon Polly (text-to-speech)
- **Edge-optimized**: CloudFront for low-latency global access

---

## 📊 Impact & Metrics

### Target Audience

- **100 million** small and marginal farmers in India
- **Rural and semi-urban** areas with limited internet connectivity

### Expected Outcomes

- **20-30% reduction** in crop losses through early disease detection
- **15-20% increase** in farmer income through better market timing
- **50% reduction** in advisory costs compared to traditional services
- **24/7 availability** vs. limited hours of human advisors


## 🎓 Innovation & Uniqueness

### What Makes Krishhi Mitraa Different?

1. **Agentic AI for Indian Agriculture**
   - Uses Bedrock Agent for intelligent tool orchestration
   - Not just a chatbot - dynamically selects appropriate actions

2. **RAG-Powered Knowledge**
   - Accurate and cited responses from agricultural documents
   - Reduces AI hallucinations with grounded information

3. **Multi-Modal Intelligence**
   - Text chat + image analysis + voice analysis
   - Comprehensive farming support in one platform

4. **Hyper-Local Context**
   - Location-aware recommendations
   - Crop-specific advice
   - Season-based suggestions

5. **Cost-Effective at Scale**
   - Serverless architecture keeps costs low
   - Affordable for government/NGO deployment

---

## 📚 Technology Stack Summary

**Frontend**: HTML5, CSS3, JavaScript
**Backend**: Python 3.12, AWS Lambda
**AI/ML**: Amazon Bedrock, Knowledge Base
**Storage**: Amazon S3, DynamoDB, Amazon S3 Vectors
**CDN**: Amazon CloudFront
**Monitoring**: Amazon CloudWatch
**Voice**: Amazon Transcribe (Speech-to-Text), Amazon Polly (Text-to-Speech)

### AWS Services Showcase

- ✅ Amazon Bedrock (Agent, Knowledge Bases)
- ✅ AWS Lambda 
- ✅ Amazon CloudFront
- ✅ Amazon S3
- ✅ Amazon DynamoDB
- ✅ Amazon S3 Vectors
- ✅ Amazon CloudWatch
- ✅ Amazon Transcribe
- ✅ Amazon Polly

## 🎉 Conclusion

**Krishhi Mitraa** represents the future of agricultural advisory services in India. By combining the power of Amazon Bedrock's agentic AI with deep agricultural knowledge, we're creating a solution that can:

- **Empower** 100 million farmers with expert advice
- **Reduce** crop losses by 20-30%
- **Increase** farmer income by 15-20%
- **Scale** to serve the entire nation

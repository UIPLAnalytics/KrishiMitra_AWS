"""
Krishhi Mitraa - Crop Analyst Tool (Bedrock Agent Action Group)
Analyzes crop images for diseases and pests
"""

import json
import boto3
import base64
import re

bedrock = boto3.client('bedrock-runtime', region_name='ap-south-1')
s3 = boto3.client('s3')

def lambda_handler(event, context):
    print(f"Event: {json.dumps(event)}")
    
    try:
        # Get parameters from request body
        request_body = event.get('requestBody', {})
        content = request_body.get('content', {})
        app_json = content.get('application/json', {})
        properties = app_json.get('properties', [])
        
        # Get inputText which contains the full message with image URL
        input_text = event.get('inputText', '')
        
        crop_type = None
        symptoms = None
        image_url = None
        
        # Extract parameters from properties
        for prop in properties:
            if prop['name'] == 'crop_type':
                crop_type = prop['value']
            elif prop['name'] == 'symptoms':
                symptoms = prop['value']
            elif prop['name'] == 'image_url':
                image_url = prop['value']
        
        # Extract image URL from inputText if not in parameters
        if not image_url and input_text:
            # Look for both formats
            patterns = [
                r'\[CROP_IMAGE_URL:\s*(s3://[^\]]+)\]',
                r'\[Image uploaded:\s*(s3://[^\]]+)\]',
                r's3://krishi-mitra-images-[^\s\]]+',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, input_text)
                if match:
                    image_url = match.group(1) if match.groups() else match.group(0)
                    print(f"Extracted image URL from inputText: {image_url}")
                    break
        
        if not symptoms:
            symptoms = "general health check"
        if not crop_type:
            crop_type = "crop"
        
        print(f"Analysis request - Crop: {crop_type}, Symptoms: {symptoms}, Image: {image_url}")
        
        # Check if image is provided
        if image_url and image_url.startswith('s3://'):
            result = analyze_with_image(crop_type, symptoms, image_url)
        else:
            result = analyze_without_image(crop_type, symptoms)
        
        print(result)
        return {
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 200,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'result': result})
                    }
                }
            }
        }
        
    except Exception as e:
        print(f"Error: {e}")
        return {
            'response': {
                'actionGroup': event['actionGroup'],
                'apiPath': event['apiPath'],
                'httpMethod': event['httpMethod'],
                'httpStatusCode': 500,
                'responseBody': {
                    'application/json': {
                        'body': json.dumps({'error': str(e)})
                    }
                }
            }
        }

def analyze_with_image(crop_type, symptoms, image_url):
    """Analyze crop with image using Claude 3.5 Sonnet (vision model)"""
    try:
        # Parse S3 URL
        s3_match = re.match(r's3://([^/]+)/(.+)', image_url)
        if not s3_match:
            return analyze_without_image(crop_type, symptoms)
        
        bucket = s3_match.group(1)
        key = s3_match.group(2)
        
        print(f"Analyzing image from s3://{bucket}/{key}")
        
        # Get image from S3
        try:
            response = s3.get_object(Bucket=bucket, Key=key)
            image_bytes = response['Body'].read()
            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            print(f"Successfully retrieved image, size: {len(image_bytes)} bytes")
        except Exception as s3_error:
            print(f"S3 error: {s3_error}")
            return f"""**❌ Image Access Failed**

Could not retrieve your uploaded image from storage.

**Error:** {str(s3_error)}

**Proceeding with text-based analysis:**

""" + analyze_without_image(crop_type, symptoms)
        
        # Use Claude 3.5 Sonnet for vision analysis
        prompt = f"""You are an expert agricultural pathologist analyzing a crop image.

**Crop:** {crop_type}
**Reported Issue:** {symptoms}

Analyze the image and provide:

**🔍 What I See:** Describe visible symptoms/issues
**🦠 Diagnosis:** Specific disease/problem (confidence %)
**⚠️ Severity:** Low/Medium/High/Critical
**💊 Immediate Steps:** 2-3 actions for TODAY
**📋 Treatment Plan:** 7-day detailed plan
**💰 Cost Estimate:** In Indian Rupees
**🛡️ Prevention:** Future prevention tips

Keep concise but detailed. Focus on practical solutions for Indian farmers."""

        try:
            response = bedrock.invoke_model(
                modelId='apac.anthropic.claude-3-7-sonnet-20250219-v1:0',
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 1000,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image",
                                    "source": {
                                        "type": "base64",
                                        "media_type": "image/jpeg",
                                        "data": image_base64
                                    }
                                },
                                {
                                    "type": "text",
                                    "text": prompt
                                }
                            ]
                        }
                    ]
                })
            )
            
            response_body = json.loads(response['body'].read())
            analysis = response_body['content'][0]['text']
            
            result = f"""📸 **AI Vision Analysis Complete**

{analysis}

---
📞 **Get Help:**
• KVK Helpline: 1800-180-1551
• Agricultural Extension Officer
• Local Krishi Vigyan Kendra

🤖 **Powered by:** Claude 3.5 Sonnet Vision AI"""
            
        except Exception as bedrock_error:
            print(f"Bedrock vision error: {bedrock_error}")
            result = f"""**❌ AI Vision Analysis Failed**

**Error:** {str(bedrock_error)}

**Proceeding with text-based analysis:**

""" + analyze_without_image(crop_type, symptoms)
        
    except Exception as e:
        print(f"Vision analysis error: {e}")
        result = f"""**❌ Image Analysis Error**

**Error:** {str(e)}

**Proceeding with text-based analysis:**

""" + analyze_without_image(crop_type, symptoms)
    
    return result

def analyze_without_image(crop_type, symptoms):
    """Analyze crop without image using text-based AI"""
    prompt = f"""Analyze this crop health issue:

**Crop:** {crop_type}
**Symptoms:** {symptoms}

Provide:
• **Likely Diagnosis:** With confidence %
• **Severity:** Assessment level
• **Immediate Actions:** 3 steps for today
• **Treatment Plan:** 7-day plan with products
• **Cost:** Estimate in Indian Rupees
• **Prevention:** Future tips

Keep practical for Indian farmers. Max 150 words."""

    try:
        response = bedrock.invoke_model(
            modelId='apac.anthropic.claude-3-7-sonnet-20250219-v1:0',
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 700,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            })
        )
        
        response_body = json.loads(response['body'].read())
        analysis = response_body['content'][0]['text']
        
        result = f"""🔬 **Text-Based Crop Analysis**

{analysis}

---
💡 **Tip:** Upload a clear photo of affected plants for more accurate visual diagnosis!

📞 **Support:** 1800-180-1551 (Kisan Call Centre)"""
        
    except Exception as e:
        print(f"Text analysis error: {e}")
        result = f"""**🌾 Basic Crop Advisory**

**Issue:** {symptoms} in {crop_type}

**Common Causes:**
• Nutrient deficiency (NPK imbalance)
• Pest infestation (aphids, caterpillars)
• Fungal/bacterial disease
• Water stress (over/under watering)

**Immediate Actions:**
1. Inspect plants for visible pests
2. Check soil moisture levels
3. Apply balanced fertilizer (NPK 19:19:19)

**Cost:** ₹800-2,000 per acre
**Contact:** Local Agricultural Extension Officer

📞 **Helpline:** 1800-180-1551"""
    
    return result

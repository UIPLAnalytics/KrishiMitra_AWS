import json
import boto3
import os
from datetime import datetime
import hashlib

# Initialize Bedrock client
bedrock_agent_runtime = boto3.client('bedrock-agent-runtime', region_name='ap-south-1')
dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
user_profiles_table = dynamodb.Table('UserProfiles')

def log_user_profile(session_id, user_context):
    """Log user profile to DynamoDB"""
    timestamp = datetime.now().isoformat()
    
    # Generate userId from name and timestamp
    user_name = user_context.get('name', 'Unknown')
    user_id = hashlib.md5(f"{{user_name}}-{{session_id}}".encode()).hexdigest()[:16]
    
    try:
        print("Inserting data in user profiles table")
        user_profiles_table.put_item(
            Item={
                'userId': user_id,  # Primary key
                'sessionId': session_id,
                'timestamp': timestamp,
                'name': user_context.get('name', 'Unknown'),
                'state': user_context.get('state', 'Unknown'),
                'district': user_context.get('district', 'Unknown'),
                'crops': user_context.get('crops', 'Unknown'),
                'landSize': str(user_context.get('land', '0')),
                'lastActive': timestamp
            }
        )
        print(f"Successfully logged user profile: {user_id}")
    except Exception as e:
        print(f"DynamoDB put_item error: {e}")



def lambda_handler(event, context):
    print("Event received:", json.dumps(event, default=str))
    
    # Comprehensive CORS headers
    cors_headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token,X-Requested-With',
        'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS',
        'Access-Control-Max-Age': '86400',
        'Content-Type': 'application/json'
    }
    
    # Handle OPTIONS preflight request
    if event.get('requestContext', {}).get('http', {}).get('method') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({'message': 'CORS preflight successful'})
        }
    
    # Also check for direct OPTIONS method
    if event.get('httpMethod') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({'message': 'CORS preflight successful'})
        }
    
    try:
        # Parse body - handle both string and object
        body_content = event.get('body', '{}')
        if isinstance(body_content, str):
            try:
                body = json.loads(body_content)
            except:
                body = {}
        else:
            body = body_content or {}
            
        message = body.get('message', '')
        session_id = body.get('sessionId', f'session-{int(datetime.now().timestamp())}')
        user_context = body.get('userContext', {})
        image_url = body.get('imageUrl')
        
        print(f"Processing message: {message}")
        print(f"Session ID: {session_id}")
        print(f"User context: {user_context}")
        
        if not message:
            return {
                'statusCode': 400,
                'headers': cors_headers,
                'body': json.dumps({'error': 'Message is required'})
            }
        
        # Enhance message with context
        enhanced_message = f"User: {user_context.get('name', 'Farmer')} from {user_context.get('district', 'India')}\n"
        enhanced_message += f"Crops: {user_context.get('crops', 'various')}\n"
        enhanced_message += f"Land: {user_context.get('land', 'N/A')} hectares\n\n"
        enhanced_message += f"Question: {message}"
        
        if image_url:
            enhanced_message += f"\n[Image URL: {image_url}]"
        
        print(f"Enhanced message: {enhanced_message}")
        
        # Invoke Bedrock Agent
        print(f"Invoking agent {'P1C8RFUKHE'} with alias {'FWP7TPNTJT'}")
        
        response = bedrock_agent_runtime.invoke_agent(
            agentId='P1C8RFUKHE',
            agentAliasId='FWP7TPNTJT',
            sessionId=session_id,
            inputText=enhanced_message
        )
        
        print("Agent invoked successfully")
        
        # Collect response
        agent_response = ""
        event_stream = response['completion']
        
        for event in event_stream:
            if 'chunk' in event:
                chunk = event['chunk']
                if 'bytes' in chunk:
                    agent_response += chunk['bytes'].decode('utf-8')
        
        print(f"Agent response: {agent_response}")

                # Log to DynamoDB
        try:
            table = dynamodb.Table('AgentSessions')
            table.put_item(
                Item={
                    'sessionId': session_id,
                    'timestamp': datetime.now().isoformat(),
                    'userMessage': message,
                    'agentResponse': agent_response,
                    'userContext': json.dumps(user_context),
                    'imageUrl': image_url or 'none'
                }
            )
        except Exception as log_error:
            print(f"Logging error: {log_error}")

        
        try:
            log_user_profile(session_id, user_context)
            print(f"Logged user profile for session: {{session_id}}")
        except Exception as e:
            print(f"Error logging user profile: {{e}}")
        
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({
                'response': agent_response,
                'sessionId': session_id
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            'statusCode': 500,
            'headers': cors_headers,
            'body': json.dumps({'error': str(e)})
        }


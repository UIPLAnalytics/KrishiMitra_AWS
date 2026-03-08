"""
Krishhi Mitraa - Image Upload Handler Lambda Function
Handles crop image uploads to S3
"""

import json
import boto3
import base64
import uuid
from datetime import datetime

s3_client = boto3.client('s3')
BUCKET_NAME = 'krishi-mitra-images-381492244990-1772348022'

def lambda_handler(event, context):
    cors_headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Allow-Methods': 'POST,OPTIONS',
        'Content-Type': 'application/json'
    }
    
    if event.get('requestContext', {}).get('http', {}).get('method') == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({'message': 'OK'})
        }
    
    try:
        body = json.loads(event.get('body', '{}'))
        image_data = body.get('image', '')
        session_id = body.get('sessionId', 'unknown')
        
        if not image_data:
            return {
                'statusCode': 400,
                'headers': cors_headers,
                'body': json.dumps({'error': 'No image data'})
            }
        
        # Decode base64
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        
        # Generate unique filename
        filename = f"uploads/{session_id}/{uuid.uuid4()}.jpg"
        
        # Upload to S3
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=filename,
            Body=image_bytes,
            ContentType='image/jpeg'
        )
        
        image_url = f"s3://{BUCKET_NAME}/{filename}"
        
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({
                'imageUrl': image_url,
                'message': 'Image uploaded successfully'
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': cors_headers,
            'body': json.dumps({'error': str(e)})
        }


'''
Voice API Lambda Function - Handles audio input from farmers, converts speech to text using Transcribe, processes query through Bedrock Agent, and returns synthesized speech response using Polly in regional languages
'''

import json
import boto3
import base64
import os
import time
from datetime import datetime

# Initialize clients
bedrock_runtime = boto3.client('bedrock-runtime', region_name='us-east-1')
transcribe = boto3.client('transcribe', region_name='ap-south-1')
polly = boto3.client('polly', region_name='ap-south-1')
s3 = boto3.client('s3', region_name='ap-south-1')

def lambda_handler(event, context):
    """Voice processing with Transcribe + Claude + Polly"""
    print("Voice request received")
    print(event)

    cors_headers = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': '*',
        'Access-Control-Allow-Methods': '*',
        'Content-Type': 'application/json'
    }
    
    if event.get('requestContext', {}).get('http', {}).get('method') == 'OPTIONS':
        return {'statusCode': 200, 'headers': cors_headers, 'body': json.dumps({'message': 'OK'})}
    
    try:
        body = json.loads(event.get('body', '{}'))
        audio_data = body.get('audioData', '')
        language = body.get('language', 'hi-IN')
        session_id = body.get('sessionId', f'session-{int(time.time())}')
        user_context = body.get('userContext', {})
        
        if not audio_data:
            return {'statusCode': 400, 'headers': cors_headers, 'body': json.dumps({'error': 'Audio required'})}
        
        print(f"Language: {language}, Session: {session_id}")
        
        # System prompt
        system_prompt = f"""You are Krishhi Mitraa, an AI agricultural advisor for Indian farmers.

User: {user_context.get('name', 'Farmer')} from {user_context.get('district', 'India')}, {user_context.get('state', 'India')}
Crops: {user_context.get('crops', 'various')}
Land: {user_context.get('land', 'N/A')} hectares
CRITICAL: If the question is asked in hindi language then output the response in hindi language. If the question is asked in english language then output the response in english language. 
Keep responses under 100 words. Be practical and actionable."""
        
        # Step 1: Transcribe
        bucket_name = 'krishi-mitra-images-381492244990-1772348022'
        timestamp = int(time.time() * 1000)  # milliseconds for uniqueness
        audio_key = f"temp-audio/{session_id}/input-{timestamp}.webm"
        
        audio_bytes = base64.b64decode(audio_data)
        print(f"Audio size: {len(audio_bytes)} bytes")
        s3.put_object(Bucket=bucket_name, Key=audio_key, Body=audio_bytes, ContentType='audio/webm')
        print(f"Audio uploaded to S3: {audio_key}")
        
        # Use a more unique job name to avoid conflicts
        job_name = f"krishi-{timestamp}-{session_id[:8]}"
        
        # Check if job exists and delete if needed
        try:
            existing_job = transcribe.get_transcription_job(TranscriptionJobName=job_name)
            if existing_job:
                transcribe.delete_transcription_job(TranscriptionJobName=job_name)
                print(f"Deleted existing job: {job_name}")
                time.sleep(2)  # Wait longer for deletion to complete
        except transcribe.exceptions.BadRequestException:
            # Job doesn't exist, which is fine
            pass
        except Exception as e:
            print(f"Error checking existing job: {e}")
        
        print(f"Starting transcription job: {job_name}")
        try:
            transcribe.start_transcription_job(
                TranscriptionJobName=job_name,
                Media={'MediaFileUri': f's3://{bucket_name}/{audio_key}'},
                MediaFormat='webm',
                LanguageCode=language,
                OutputBucketName=bucket_name,
                OutputKey=f"temp-transcripts/{session_id}/"
            )
        except Exception as e:
            print(f"Error starting transcription job: {e}")
            raise Exception(f"Failed to start transcription: {str(e)}")
        
        # Wait for transcription with exponential backoff
        transcribed_text = ""
        max_attempts = 20  # Increased from 15
        wait_time = 1  # Start with 1 second
        
        for attempt in range(max_attempts):
            try:
                job = transcribe.get_transcription_job(TranscriptionJobName=job_name)
                status = job['TranscriptionJob']['TranscriptionJobStatus']
                print(f"Transcription attempt {attempt + 1}/{max_attempts}: Status = {status}")
            except Exception as e:
                print(f"Error getting job status: {e}")
                time.sleep(wait_time)
                wait_time = min(wait_time * 1.5, 5)  # Exponential backoff, max 5 seconds
                continue
            
            if status == 'COMPLETED':
                uri = job['TranscriptionJob']['Transcript']['TranscriptFileUri']
                print(f"Transcript URI: {uri}")
                
                # Extract key from URI - handle both S3 and HTTPS formats
                if uri.startswith('s3://'):
                    # Format: s3://bucket-name/key
                    key = uri.replace(f's3://{bucket_name}/', '')
                else:
                    # Format: https://s3.region.amazonaws.com/bucket-name/key
                    # or https://bucket-name.s3.region.amazonaws.com/key
                    if '.amazonaws.com/' in uri:
                        path = uri.split('.amazonaws.com/')[-1]
                        # Remove bucket name if present at start
                        if path.startswith(bucket_name + '/'):
                            key = path.replace(bucket_name + '/', '', 1)
                        else:
                            key = path
                    else:
                        raise Exception(f"Unexpected URI format: {uri}")
                
                print(f"Transcript key: {key}")
                
                try:
                    obj = s3.get_object(Bucket=bucket_name, Key=key)
                    data = json.loads(obj['Body'].read())
                    transcribed_text = data['results']['transcripts'][0]['transcript']
                    print(f"Successfully extracted transcript: {transcribed_text[:50]}...")
                except Exception as e:
                    print(f"Error reading transcript from S3: {e}")
                    print(f"Attempted bucket: {bucket_name}, key: {key}")
                    raise
                break
            elif status == 'FAILED':
                failure_reason = job['TranscriptionJob'].get('FailureReason', 'Unknown')
                print(f"Transcription failed: {failure_reason}")
                raise Exception(f"Transcription failed: {failure_reason}")
            
            # Wait before next check with exponential backoff
            time.sleep(wait_time)
            wait_time = min(wait_time * 1.5, 5)  # Exponential backoff, max 5 seconds
        
        if not transcribed_text:
            raise Exception("Transcription timeout")
        
        print(f"Transcribed: {transcribed_text}")
        
        # Step 2: Get response from Claude
        prompt = f"""{system_prompt}

Question: {transcribed_text}"""
        
        response = bedrock_runtime.converse(
            modelId='us.amazon.nova-pro-v1:0',
            messages=[{'role': 'user', 'content': [{'text': prompt}]}],
            inferenceConfig={'maxTokens': 200, 'temperature': 0.7}
        )
        
        response_text = response['output']['message']['content'][0]['text']
        print(f"Response: {response_text[:100]}...")
        
        # Step 3: Convert to speech
        voice_id = 'Aditi' if language.startswith('hi') else 'Joanna'
        polly_response = polly.synthesize_speech(
            Text=response_text,
            OutputFormat='mp3',
            VoiceId=voice_id,
            Engine='neural' if voice_id == 'Joanna' else 'standard'
        )
        
        audio_stream = polly_response['AudioStream'].read()
        audio_base64 = base64.b64encode(audio_stream).decode('utf-8')
        
        # Cleanup
        try:
            s3.delete_object(Bucket=bucket_name, Key=audio_key)
            #transcribe.delete_transcription_job(TranscriptionJobName=job_name)
        except:
            pass
        
        return {
            'statusCode': 200,
            'headers': cors_headers,
            'body': json.dumps({
                'audioResponse': audio_base64,
                'textResponse': response_text,
                'transcribedText': transcribed_text,
                'sessionId': session_id,
                'method': 'transcribe-claude-polly'
            })
        }
        
    except Exception as e:
        error_msg = str(e)
        print(f"Error: {error_msg}")
        import traceback
        traceback.print_exc()
        
        # Return more specific error messages
        if 'Transcription failed' in error_msg:
            error_response = {'error': 'Transcription failed. Please speak clearly and try again.'}
        elif 'Transcription timeout' in error_msg:
            error_response = {'error': 'Transcription took too long. Please try again with a shorter message.'}
        elif 'Audio required' in error_msg:
            error_response = {'error': 'No audio received. Please try recording again.'}
        else:
            error_response = {'error': f'Voice processing error: {error_msg}'}
        
        return {'statusCode': 500, 'headers': cors_headers, 'body': json.dumps(error_response)}


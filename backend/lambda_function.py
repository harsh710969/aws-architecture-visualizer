import json
import boto3
import time
import uuid

# Global client instantiations leverage AWS execution context caching to reduce latency overhead
ec2_client = boto3.client('ec2')
rds_client = boto3.client('rds')
lambda_client = boto3.client('lambda')
dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('ArchitectureVisualizerLogs')

def lambda_handler(event, context):
    start_time = time.time()
    
    # Process CORS preflight requests securely
    if event.get('httpMethod') == 'OPTIONS':
        return create_response(200, {"message": "CORS preflight checks cleared"})
        
    try:
        body = json.loads(event.get('body', '{}'))
        target_service = body.get('service', '').lower()
    except Exception:
        return create_response(400, {"error": "Invalid JSON format detected"})
        
    status_data = {}
    
    try:
        if target_service == 'ec2':
            response = ec2_client.describe_instances(
                Filters=[{'Name': 'instance-state-name', 'Values': ['running', 'pending', 'stopped']}]
            )
            instances = []
            for reservation in response.get('Reservations', []):
                for inst in reservation.get('Instances', []):
                    instances.append({
                        "InstanceId": inst['InstanceId'],
                        "State": inst['State']['Name'],
                        "Type": inst['InstanceType']
                    })
            status_data = {"status": "ONLINE", "details": f"Discovered {len(instances)} active infrastructure node(s).", "metrics": instances}
            
        elif target_service == 'rds':
            # Queries the provisioning serverless/provisioned cluster assets
            response = rds_client.describe_db_clusters()
            dbs = []
            for cluster in response.get('DBClusters', []):
                dbs.append({
                    "DBClusterIdentifier": cluster['DBClusterIdentifier'],
                    "Status": cluster['Status'],
                    "Engine": cluster['Engine']
                })
            status_data = {"status": "ONLINE", "details": f"Discovered {len(dbs)} database cluster topology deployments.", "metrics": dbs}
            
        elif target_service == 'lambda':
            response = lambda_client.get_function(FunctionName=context.function_name)
            config = response.get('Configuration', {})
            status_data = {
                "status": "ONLINE",
                "details": f"Target handler lambda routine function operational.",
                "metrics": {"MemoryAllocated": config['MemorySize'], "TimeoutWindow": config['Timeout'], "Runtime": config['Runtime']}
            }
        else:
            return create_response(400, {"error": f"Target AWS abstraction asset service mapping '{target_service}' unsupported."})
            
    except Exception as error:
        status_data = {"status": "OFFLINE", "details": f"AWS Core SDK Exception raised: {str(error)}"}
        
    execution_duration = round((time.time() - start_time) * 1000, 2)
    request_id = str(uuid.uuid4())
    
    # Persistent state audit log generation with absolute structural safety
    try:
        table.put_item(
            Item={
                'requestId': request_id,
                'timestamp': int(time.time()),
                'targetService': target_service,
                'executionLatencyMs': str(execution_duration),
                'healthStatus': status_data['status'],
                'ttl': int(time.time()) + 86400  # Automatic data scrubbing 24h expiration
            }
        )
    except Exception as e:
        print(f"DynamoDB non-blocking storage write fail: {str(e)}")

    output_payload = {
        "requestId": request_id,
        "service": target_service,
        "latencyMs": execution_duration,
        "payload": status_data
    }
    
    return create_response(200, output_payload)

def create_response(status_code, body_content):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
            "Access-Control-Allow-Methods": "OPTIONS,POST"
        },
        "body": json.dumps(body_content)
    }


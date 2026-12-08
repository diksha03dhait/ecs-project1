
pipeline {
    agent any

    environment {
        AWS_REGION = 'ap-south-1'
        AWS_ACCOUNT_ID = '700487489769'
        ECR_REPOSITORY = 'employee-api'
        IMAGE_TAG = "${BUILD_NUMBER}"
        ECR_REGISTRY = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
        ECS_CLUSTER = 'employee-api-cluster'
        ECS_SERVICE = 'employee-api-task-service-dgfe0h0f'
        TASK_FAMILY = 'employee-api-task'
    }

    stages {
        stage('Checkout Code') {
            steps {
                checkout scm
                echo 'Code checked out from GitHub'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build -t employee-api:${IMAGE_TAG} .
                    docker tag employee-api:${IMAGE_TAG} \
                    ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}
                '''
            }
        }

        stage('Push Image to ECR') {
            steps {
                sh '''
                    aws ecr get-login-password --region ${AWS_REGION} | \
                    docker login --username AWS --password-stdin ${ECR_REGISTRY}

                    docker push ${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}
                '''
            }
        }

        stage('Deploy to ECS') {
            steps {
                sh '''
                    set -e

                    export IMAGE_URI="${ECR_REGISTRY}/${ECR_REPOSITORY}:${IMAGE_TAG}"

                    aws ecs describe-task-definition \
                    --task-definition ${TASK_FAMILY} \
                    --region ${AWS_REGION} \
                    --query taskDefinition \
                    --output json > taskdef.json

                    python3 - <<'PY'
import json
import os

with open("taskdef.json") as f:
    task = json.load(f)

image_uri = os.environ["IMAGE_URI"]
container_name = "employee-api-container"
found = False

for container in task["containerDefinitions"]:
    if container["name"] == container_name:
        container["image"] = image_uri
        found = True

if not found:
    raise SystemExit("Expected container not found in task definition")

for key in [
    "taskDefinitionArn",
    "revision",
    "status",
    "requiresAttributes",
    "compatibilities",
    "registeredAt",
    "registeredBy",
    "deregisteredAt"
]:
    task.pop(key, None)

with open("taskdef.json", "w") as f:
    json.dump(task, f)
PY

                    TASK_DEF_ARN=$(aws ecs register-task-definition \
                    --cli-input-json file://taskdef.json \
                    --region ${AWS_REGION} \
                    --query 'taskDefinition.taskDefinitionArn' \
                    --output text)

                    echo "New Task Definition: ${TASK_DEF_ARN}"

                    aws ecs update-service \
                    --cluster ${ECS_CLUSTER} \
                    --service ${ECS_SERVICE} \
                    --task-definition ${TASK_DEF_ARN} \
                    --region ${AWS_REGION}

                    aws ecs wait services-stable \
                    --cluster ${ECS_CLUSTER} \
                    --services ${ECS_SERVICE} \
                    --region ${AWS_REGION}

                    echo "ECS deployment completed successfully"
                '''
            }
        }
    }
}

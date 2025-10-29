#!/bin/bash

# Remote Desktop Support System - Kubernetes Deployment Script
# Usage: ./deploy.sh [environment]
# Example: ./deploy.sh production

set -e

ENVIRONMENT=${1:-production}
NAMESPACE="remote-desktop"

echo "🚀 Deploying Remote Desktop Support System to Kubernetes"
echo "Environment: $ENVIRONMENT"
echo "Namespace: $NAMESPACE"
echo ""

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl is not installed. Please install kubectl first."
    exit 1
fi

# Check if cluster is accessible
if ! kubectl cluster-info &> /dev/null; then
    echo "❌ Cannot connect to Kubernetes cluster. Please check your kubeconfig."
    exit 1
fi

echo "✅ Kubernetes cluster is accessible"
echo ""

# Create namespace
echo "📦 Creating namespace..."
kubectl apply -f namespace.yaml

# Create ConfigMaps and Secrets
echo "🔐 Creating ConfigMaps and Secrets..."
kubectl apply -f configmap.yaml
kubectl apply -f secrets.yaml

# Create PVCs
echo "💾 Creating Persistent Volume Claims..."
kubectl apply -f postgres-pvc.yaml
kubectl apply -f redis-pvc.yaml
kubectl apply -f logs-pvc.yaml

# Deploy databases
echo "🗄️  Deploying databases..."
kubectl apply -f postgres-deployment.yaml
kubectl apply -f redis-deployment.yaml

# Wait for databases to be ready
echo "⏳ Waiting for databases to be ready..."
kubectl wait --for=condition=ready pod -l app=postgres -n $NAMESPACE --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n $NAMESPACE --timeout=300s

# Deploy applications
echo "🚀 Deploying applications..."
kubectl apply -f signalling-deployment.yaml
kubectl apply -f backend-deployment.yaml
kubectl apply -f coturn-statefulset.yaml

# Wait for applications to be ready
echo "⏳ Waiting for applications to be ready..."
kubectl wait --for=condition=ready pod -l app=signalling -n $NAMESPACE --timeout=300s
kubectl wait --for=condition=ready pod -l app=backend -n $NAMESPACE --timeout=300s
kubectl wait --for=condition=ready pod -l app=coturn -n $NAMESPACE --timeout=300s

# Deploy HPA
echo "📈 Deploying Horizontal Pod Autoscalers..."
kubectl apply -f hpa-signalling.yaml
kubectl apply -f hpa-backend.yaml

# Deploy Ingress
echo "🌐 Deploying Ingress..."
kubectl apply -f ingress.yaml

# Deploy Network Policy
echo "🔒 Deploying Network Policy..."
kubectl apply -f network-policy.yaml

echo ""
echo "✅ Deployment completed successfully!"
echo ""
echo "📊 Deployment status:"
kubectl get all -n $NAMESPACE

echo ""
echo "🔍 To check logs:"
echo "  kubectl logs -f deployment/signalling -n $NAMESPACE"
echo "  kubectl logs -f deployment/backend -n $NAMESPACE"
echo "  kubectl logs -f statefulset/coturn -n $NAMESPACE"

echo ""
echo "🌐 To access services:"
echo "  kubectl port-forward svc/signalling-service 3000:3000 -n $NAMESPACE"
echo "  kubectl port-forward svc/backend-service 8000:8000 -n $NAMESPACE"

echo ""
echo "📈 To check HPA status:"
echo "  kubectl get hpa -n $NAMESPACE"

echo ""
echo "🎉 Done!"

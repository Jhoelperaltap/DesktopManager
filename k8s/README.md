# Kubernetes Deployment Guide

## Overview

This directory contains Kubernetes manifests for deploying the Remote Desktop Support System to a Kubernetes cluster.

## Prerequisites

- Kubernetes cluster (v1.24+)
- kubectl configured
- Ingress controller (nginx-ingress recommended)
- cert-manager (for TLS certificates)
- Storage class configured (for PVCs)

## Architecture

\`\`\`
┌─────────────────────────────────────────────────────────────┐
│                         Ingress                              │
│  (remote-desktop.local, api.*, signalling.*)                │
└────────────────┬────────────────────────────────────────────┘
                 │
        ┌────────┴────────┐
        │                 │
   ┌────▼────┐      ┌────▼────┐
   │Signalling│      │ Backend │
   │(3 pods) │      │(3 pods) │
   │   HPA   │      │   HPA   │
   └────┬────┘      └────┬────┘
        │                │
        └────────┬────────┘
                 │
        ┌────────┴────────┐
        │                 │
   ┌────▼────┐      ┌────▼────┐      ┌────────┐
   │PostgreSQL│      │  Redis  │      │ coturn │
   │(1 pod)  │      │(1 pod)  │      │(3 pods)│
   │  PVC    │      │  PVC    │      │StatefulSet│
   └─────────┘      └─────────┘      └────────┘
\`\`\`

## Components

### Deployments
- **signalling**: Node.js signalling server (3 replicas, HPA enabled)
- **backend**: Django REST API (3 replicas, HPA enabled)
- **postgres**: PostgreSQL database (1 replica, with PVC)
- **redis**: Redis cache (1 replica, with PVC)

### StatefulSets
- **coturn**: TURN/STUN server (3 replicas, with PVCs)

### Services
- **signalling-service**: ClusterIP (port 3000)
- **backend-service**: ClusterIP (port 8000)
- **postgres-service**: ClusterIP (port 5432)
- **redis-service**: ClusterIP (port 6379)
- **coturn-service**: LoadBalancer (ports 3478, 5349, 9641)

### Ingress
- **remote-desktop-ingress**: Routes traffic to signalling and backend
  - `remote-desktop.local` → signalling
  - `api.remote-desktop.local` → backend
  - `signalling.remote-desktop.local` → signalling

### ConfigMaps & Secrets
- **remote-desktop-config**: Non-sensitive configuration
- **remote-desktop-secrets**: Sensitive data (passwords, keys)

### PVCs
- **postgres-pvc**: 20Gi for PostgreSQL data
- **redis-pvc**: 5Gi for Redis data
- **logs-pvc**: 10Gi for application logs
- **coturn-logs**: 5Gi per coturn pod (StatefulSet)

### HPA (Horizontal Pod Autoscaler)
- **signalling-hpa**: 3-10 replicas (CPU 70%, Memory 80%)
- **backend-hpa**: 3-10 replicas (CPU 70%, Memory 80%)

## Quick Start

### 1. Update Secrets

Edit `secrets.yaml` and replace all `change-this-*` values:

\`\`\`bash
# Generate secure passwords
openssl rand -base64 32  # For DB_PASSWORD
openssl rand -base64 32  # For REDIS_PASSWORD
openssl rand -base64 32  # For JWT_SECRET
openssl rand -base64 32  # For DJANGO_SECRET_KEY
openssl rand -base64 32  # For TURN_STATIC_SECRET
\`\`\`

### 2. Update ConfigMap

Edit `configmap.yaml` and update:
- `ALLOWED_HOSTS` with your domain
- `TURN_REALM` with your domain

### 3. Build and Push Docker Images

\`\`\`bash
# Build images
docker build -t your-registry/remote-desktop-signalling:latest ./signalling
docker build -t your-registry/remote-desktop-backend:latest ./backend
docker build -t your-registry/remote-desktop-coturn:latest ./coturn

# Push to registry
docker push your-registry/remote-desktop-signalling:latest
docker push your-registry/remote-desktop-backend:latest
docker push your-registry/remote-desktop-coturn:latest
\`\`\`

### 4. Update Image References

Update image names in:
- `signalling-deployment.yaml`
- `backend-deployment.yaml`
- `coturn-statefulset.yaml`

### 5. Deploy

\`\`\`bash
# Make deploy script executable
chmod +x deploy.sh

# Deploy to production
./deploy.sh production
\`\`\`

Or manually:

\`\`\`bash
# Create namespace
kubectl apply -f namespace.yaml

# Create ConfigMaps and Secrets
kubectl apply -f configmap.yaml
kubectl apply -f secrets.yaml

# Create PVCs
kubectl apply -f postgres-pvc.yaml
kubectl apply -f redis-pvc.yaml
kubectl apply -f logs-pvc.yaml

# Deploy databases
kubectl apply -f postgres-deployment.yaml
kubectl apply -f redis-deployment.yaml

# Wait for databases
kubectl wait --for=condition=ready pod -l app=postgres -n remote-desktop --timeout=300s
kubectl wait --for=condition=ready pod -l app=redis -n remote-desktop --timeout=300s

# Deploy applications
kubectl apply -f signalling-deployment.yaml
kubectl apply -f backend-deployment.yaml
kubectl apply -f coturn-statefulset.yaml

# Deploy HPA
kubectl apply -f hpa-signalling.yaml
kubectl apply -f hpa-backend.yaml

# Deploy Ingress
kubectl apply -f ingress.yaml

# Deploy Network Policy
kubectl apply -f network-policy.yaml
\`\`\`

## Verification

### Check Deployment Status

\`\`\`bash
# Get all resources
kubectl get all -n remote-desktop

# Check pod status
kubectl get pods -n remote-desktop

# Check HPA status
kubectl get hpa -n remote-desktop

# Check PVC status
kubectl get pvc -n remote-desktop

# Check ingress
kubectl get ingress -n remote-desktop
\`\`\`

### Check Logs

\`\`\`bash
# Signalling logs
kubectl logs -f deployment/signalling -n remote-desktop

# Backend logs
kubectl logs -f deployment/backend -n remote-desktop

# coturn logs
kubectl logs -f statefulset/coturn -n remote-desktop

# Postgres logs
kubectl logs -f deployment/postgres -n remote-desktop
\`\`\`

### Test Services

\`\`\`bash
# Port forward signalling
kubectl port-forward svc/signalling-service 3000:3000 -n remote-desktop

# Port forward backend
kubectl port-forward svc/backend-service 8000:8000 -n remote-desktop

# Test health endpoints
curl http://localhost:3000/health
curl http://localhost:8000/api/health/
\`\`\`

## Scaling

### Manual Scaling

\`\`\`bash
# Scale signalling
kubectl scale deployment signalling --replicas=5 -n remote-desktop

# Scale backend
kubectl scale deployment backend --replicas=5 -n remote-desktop

# Scale coturn
kubectl scale statefulset coturn --replicas=5 -n remote-desktop
\`\`\`

### HPA Monitoring

\`\`\`bash
# Watch HPA
kubectl get hpa -n remote-desktop -w

# Describe HPA
kubectl describe hpa signalling-hpa -n remote-desktop
kubectl describe hpa backend-hpa -n remote-desktop
\`\`\`

## Maintenance

### Update Secrets

\`\`\`bash
# Edit secrets
kubectl edit secret remote-desktop-secrets -n remote-desktop

# Or apply updated file
kubectl apply -f secrets.yaml
\`\`\`

### Update ConfigMap

\`\`\`bash
# Edit configmap
kubectl edit configmap remote-desktop-config -n remote-desktop

# Or apply updated file
kubectl apply -f configmap.yaml
\`\`\`

### Rolling Update

\`\`\`bash
# Update signalling
kubectl set image deployment/signalling signalling=your-registry/remote-desktop-signalling:v2 -n remote-desktop

# Update backend
kubectl set image deployment/backend backend=your-registry/remote-desktop-backend:v2 -n remote-desktop

# Check rollout status
kubectl rollout status deployment/signalling -n remote-desktop
kubectl rollout status deployment/backend -n remote-desktop
\`\`\`

### Rollback

\`\`\`bash
# Rollback signalling
kubectl rollout undo deployment/signalling -n remote-desktop

# Rollback backend
kubectl rollout undo deployment/backend -n remote-desktop
\`\`\`

### Backup Database

\`\`\`bash
# Exec into postgres pod
kubectl exec -it deployment/postgres -n remote-desktop -- bash

# Create backup
pg_dump -U postgres remote_desktop > /tmp/backup.sql

# Copy backup out
kubectl cp remote-desktop/postgres-pod-name:/tmp/backup.sql ./backup.sql
\`\`\`

### Restore Database

\`\`\`bash
# Copy backup to pod
kubectl cp ./backup.sql remote-desktop/postgres-pod-name:/tmp/backup.sql

# Exec into postgres pod
kubectl exec -it deployment/postgres -n remote-desktop -- bash

# Restore
psql -U postgres remote_desktop < /tmp/backup.sql
\`\`\`

## Troubleshooting

### Pods Not Starting

\`\`\`bash
# Describe pod
kubectl describe pod <pod-name> -n remote-desktop

# Check events
kubectl get events -n remote-desktop --sort-by='.lastTimestamp'

# Check logs
kubectl logs <pod-name> -n remote-desktop
\`\`\`

### Database Connection Issues

\`\`\`bash
# Test postgres connection
kubectl exec -it deployment/postgres -n remote-desktop -- psql -U postgres -c "SELECT 1"

# Test redis connection
kubectl exec -it deployment/redis -n remote-desktop -- redis-cli ping
\`\`\`

### Ingress Not Working

\`\`\`bash
# Check ingress
kubectl describe ingress remote-desktop-ingress -n remote-desktop

# Check ingress controller logs
kubectl logs -n ingress-nginx deployment/ingress-nginx-controller
\`\`\`

### HPA Not Scaling

\`\`\`bash
# Check metrics server
kubectl top nodes
kubectl top pods -n remote-desktop

# Check HPA events
kubectl describe hpa signalling-hpa -n remote-desktop
\`\`\`

## Cleanup

\`\`\`bash
# Delete all resources
kubectl delete namespace remote-desktop

# Or delete individually
kubectl delete -f ingress.yaml
kubectl delete -f hpa-signalling.yaml
kubectl delete -f hpa-backend.yaml
kubectl delete -f coturn-statefulset.yaml
kubectl delete -f backend-deployment.yaml
kubectl delete -f signalling-deployment.yaml
kubectl delete -f redis-deployment.yaml
kubectl delete -f postgres-deployment.yaml
kubectl delete -f logs-pvc.yaml
kubectl delete -f redis-pvc.yaml
kubectl delete -f postgres-pvc.yaml
kubectl delete -f secrets.yaml
kubectl delete -f configmap.yaml
kubectl delete -f namespace.yaml
\`\`\`

## Production Checklist

- [ ] Update all secrets with strong passwords
- [ ] Configure TLS certificates (cert-manager)
- [ ] Set up monitoring (Prometheus + Grafana)
- [ ] Configure log aggregation (ELK/Loki)
- [ ] Set up backup automation
- [ ] Configure resource limits appropriately
- [ ] Test HPA scaling
- [ ] Test rolling updates
- [ ] Test rollback procedures
- [ ] Document disaster recovery plan
- [ ] Set up alerting
- [ ] Configure network policies
- [ ] Review security settings
- [ ] Load test the system
- [ ] Document runbooks

## References

- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Horizontal Pod Autoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
- [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
\`\`\`

Now update the CHECK.md:

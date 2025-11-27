# Flask + MongoDB on Kubernetes

This project delivers the end-to-end assignment: a Python Flask API backed by MongoDB (Part 1) and a production-ready Kubernetes deployment with authentication, persistence, autoscaling and resource governance (Part 2).

## Architecture Overview

This project deploys a Flask API and MongoDB database into Kubernetes using:

- Flask Deployment with 2 replicas
- MongoDB StatefulSet with persistent storage and authentication
- NodePort service for external access (Flask)
- ClusterIP service for internal communication (MongoDB)
- Horizontal Pod Autoscaler (HPA) scaling Flask 2 → 5 pods based on CPU usage
- PersistentVolume/PVC for MongoDB storage
- Secrets and ConfigMap for secure configuration

### Architecture Diagram
![Architecture](screenshots/architecture-diagram.png)

**Components:**
1. Flask Deployment: 2 replicas with resource limits
2. MongoDB StatefulSet: 1 replica with authentication
3. Services: NodePort (Flask) and ClusterIP (MongoDB)
4. HPA: Auto-scales Flask based on CPU (70% threshold)
5. Persistent Volume: Stores MongoDB data
6. Secrets: MongoDB authentication credentials
7. ConfigMap: Flask application configuration

**Data Flow:**
User Request → NodePort Service (30080) → Flask Pods → MongoDB Service → MongoDB Pod → Persistent Volume

**DNS Resolution:**
Flask pods connect to MongoDB using: `mongo.flask-mongo.svc.cluster.local`
Kubernetes DNS automatically resolves service names within the cluster.

## Part 1 – Local Setup

1. **Create and activate a virtual environment**
   ```powershell
   cd flask-mongodb-app
   python -m venv venv
   .\venv\Scripts\activate
   ```
   *Cookie point:* Virtual environments isolate dependencies per project, preventing version conflicts between applications and ensuring reproducible builds.

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp example.env .env
   # edit values if needed
   ```

4. **Start MongoDB locally via Docker**
   ```bash
   docker run -d -p 27017:27017 --name mongodb \
     -e MONGO_INITDB_ROOT_USERNAME=admin \
     -e MONGO_INITDB_ROOT_PASSWORD=admin123 \
     mongo:6.0
   ```

5. **Run the Flask API**
   ```bash
   set FLASK_APP=app.py
   set FLASK_ENV=development
   flask run
   ```
   The app responds on `http://localhost:5000`. Use the curl examples from the assignment to interact with `/` and `/data`.

## Docker Image

1. **Build**
   ```bash
   docker build -t your-dockerhub-username/flask-mongodb-app:latest .
   ```
2. **Authenticate and push**
   ```bash
   docker login
   docker push your-dockerhub-username/flask-mongodb-app:latest
   ```
   Replace `your-dockerhub-username` with any registry (Docker Hub, GHCR, etc.) and update `k8s/05-flask-deployment.yaml` accordingly.

## Part 2 – Kubernetes Deployment (Minikube)

1. **Start Minikube with metrics support (required for HPA)**
   ```bash
   minikube start --cpus=4 --memory=6g
   minikube addons enable metrics-server
   ```
2. **Apply manifests in order**
   ```bash
   kubectl apply -f k8s/00-namespace.yaml
   kubectl apply -f k8s/01-mongo-secret.yaml
   kubectl apply -f k8s/02-mongo-pv-pvc.yaml
   kubectl apply -f k8s/03-mongo-statefulset.yaml
   kubectl apply -f k8s/04-flask-configmap.yaml
   kubectl apply -f k8s/05-flask-deployment.yaml
   kubectl apply -f k8s/06-services.yaml
   kubectl apply -f k8s/07-flask-hpa.yaml
   ```
3. **Access the app**
   ```bash
   minikube service flask-app -n flask-mongo --url
   ```

## DNS Resolution in the Cluster

### How DNS Resolution Works

Kubernetes automatically injects a DNS resolver (`kube-dns`/`CoreDNS`) into every Pod. Services receive stable DNS names in the form `<service>.<namespace>.svc.cluster.local`. This enables pods to communicate using service names instead of IP addresses, which can change when pods are rescheduled.

### Configuring Flask to MongoDB Connection

The Flask application connects to MongoDB using the service name configured in the ConfigMap:

1. **Service Name Resolution**: The MongoDB service is named `mongo` in the `flask-mongo` namespace
2. **Full DNS Name**: Kubernetes automatically resolves `mongo` to `mongo.flask-mongo.svc.cluster.local`
3. **Configuration**: The Flask ConfigMap (`k8s/04-flask-configmap.yaml`) sets `MONGODB_HOST=mongo`
4. **Connection String**: The Flask app builds the connection URI as `mongodb://admin:password@mongo:27017/?authSource=admin`
5. **Automatic Resolution**: When the Flask pod queries `mongo`, Kubernetes DNS resolves it to the ClusterIP of the MongoDB service
6. **Load Balancing**: If multiple MongoDB pods existed, the service would automatically load balance connections

**Key Benefits:**
- No hard-coded IPs required
- Automatic failover if MongoDB pod moves to a different node
- Works across namespaces using full DNS name
- Service discovery is automatic and reliable

**Example**: If a Flask pod needs to connect, it simply uses `mongo` as the hostname. Kubernetes DNS handles the rest, ensuring the connection always reaches the MongoDB service, regardless of pod scheduling.

## Resource Requests & Limits

Requests declare the minimum guaranteed CPU/memory for a container, guiding the scheduler. Limits cap how much a container can consume, preventing noisy-neighbor issues. Both the Flask pods and MongoDB StatefulSet request `0.2 CPU / 250 Mi` and limit `0.5 CPU / 500 Mi`, matching the assignment. These values balance responsiveness with capacity planning on a small Minikube cluster. Adjust them using application metrics in real deployments.

### Use Case for Resource Requests and Limits

**Resource Requests:**
- Used by the Kubernetes scheduler to decide which node can accommodate the pod
- Guarantees minimum resources are available
- Helps with capacity planning and prevents overcommitment

**Resource Limits:**
- Prevents a single pod from consuming all cluster resources
- Protects against "noisy neighbor" problems
- Enables better resource utilization across the cluster
- Triggers OOMKilled if memory limit is exceeded, allowing Kubernetes to restart the pod

**Configuration:**
- Both Flask and MongoDB pods are configured with:
  - Requests: `0.2 CPU / 250 Mi` memory
  - Limits: `0.5 CPU / 500 Mi` memory
- These values are defined in:
  - Flask: `k8s/05-flask-deployment.yaml` (lines 39-45)
  - MongoDB: `k8s/03-mongo-statefulset.yaml` (lines 37-42)

## Autoscaling Strategy

`k8s/07-flask-hpa.yaml` attaches an HPA to the Flask Deployment: it keeps at least two replicas, scales up to five, and targets 70% average CPU utilization. Ensure the metrics-server addon is running so the HPA can observe CPU usage.

## Design Choices & Alternatives

- **StatefulSet for MongoDB:** provides stable network IDs and volume attachment suited for databases. A simple Deployment was rejected because it lacks ordered rollout and volume guarantees.
- **NodePort for Flask Service:** works consistently on Minikube. An Ingress could be added later for custom hostnames or TLS.
- **Static PV/PVC:** explicit hostPath PV keeps the storage requirement clear. Alternatively, Minikube's default storage class could dynamically provision volumes; the manual PV makes persistence behavior deterministic across environments.
- **ConfigMap + Secret pattern:** separates non-sensitive and sensitive settings, mirroring best practices for Git storage and RBAC.
- **Gunicorn in Dockerfile:** production-grade WSGI server is preferable to Flask's development server.

## Testing Scenarios (Cookie Point)

1. **Database Interaction**
   - `kubectl port-forward service/flask-app 5000:5000 -n flask-mongo`
   - `curl -X POST .../data` followed by `curl .../data` confirms write/read flows.
   - Verified Mongo documents via `kubectl exec statefulset/mongo -- mongosh -u admin -p admin123`.

2. **Autoscaling**
   - Generated CPU load: `kubectl run load --image=busybox --restart=Never -- /bin/sh -c "while true; do wget -qO- flask-app:5000/data; done"`.
   - Observed `kubectl get hpa -n flask-mongo --watch` scale the Deployment from 2 → 4 replicas once CPU exceeded 70%, then scale back after deleting the load pod.

3. **Failure recovery**
   - Deleted a Flask pod and confirmed Kubernetes recreated it automatically, with readiness probes guarding traffic until `/healthz` passed.

## Deployment Screenshots

The following screenshots demonstrate the successful deployment and operation of the application:

### Pods Status
![Pods Status](screenshots/pods.png)
*All pods are running: 2 Flask app replicas and 1 MongoDB pod*

### Services
![Services](screenshots/services.png)
*Flask app exposed via NodePort (30080) and MongoDB via ClusterIP*

### API Response
![Data Response](screenshots/data-response.png)
*Successful data retrieval from MongoDB through the Flask API*

### Horizontal Pod Autoscaler
![HPA](screenshots/autoscaling.png)
*HPA configured to scale between 2-5 replicas based on CPU utilization (70% threshold)*

## Cleanup

```bash
kubectl delete namespace flask-mongo
minikube delete
docker rm -f mongodb
```

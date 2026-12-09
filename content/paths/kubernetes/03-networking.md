---
title: "Networking"
weight: 3
---

# Networking

How pods communicate with each other, how services expose pods to the cluster and the outside world, and how to control traffic flow.

---

## Pod Networking Model

Kubernetes imposes a flat networking model with three fundamental rules:

1. **Every pod gets its own IP address** — no NAT between pods
2. **All pods can communicate with all other pods** without NAT (across nodes)
3. **Agents on a node can communicate with all pods on that node**

This is implemented by CNI (Container Network Interface) plugins:

| CNI Plugin | Notable Features |
|------------|-----------------|
| **Calico** | NetworkPolicy support, BGP routing, widely used |
| **Cilium** | eBPF-based, advanced observability, identity-aware policies |
| **Flannel** | Simple overlay network (VXLAN), no NetworkPolicy |
| **AWS VPC CNI** | Pods get real VPC IPs (EKS default) |
| **Weave Net** | Encrypted overlay, easy setup |

```mermaid
graph LR
    subgraph Node 1 - 10.0.1.x
        PA[Pod A<br>10.244.1.5]
        PB[Pod B<br>10.244.1.6]
    end
    subgraph Node 2 - 10.0.2.x
        PC[Pod C<br>10.244.2.3]
        PD[Pod D<br>10.244.2.4]
    end
    PA <-->|Direct IP| PC
    PB <-->|Direct IP| PD
```

> Containers within the same pod share the network namespace — they communicate via `localhost`.

---

## Services

Pods are ephemeral — they get new IPs when rescheduled. **Services** provide a stable endpoint (IP + DNS name) that load-balances across matching pods.

### Service Types

| Type | Scope | Use Case |
|------|-------|----------|
| **ClusterIP** | Internal to cluster | Default. Pod-to-pod communication within cluster |
| **NodePort** | External via node IP:port | Development, non-cloud environments |
| **LoadBalancer** | External via cloud LB | Production external traffic (creates cloud LB) |
| **ExternalName** | DNS CNAME | Alias to external service (e.g., RDS endpoint) |

### ClusterIP Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-api
spec:
  type: ClusterIP         # Default
  selector:
    app: backend
  ports:
    - name: http
      port: 80            # Service port (what clients connect to)
      targetPort: 8080    # Container port (where pod listens)
      protocol: TCP
```

Accessible at: `backend-api.{namespace}.svc.cluster.local:80`

### NodePort Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: frontend
spec:
  type: NodePort
  selector:
    app: frontend
  ports:
    - port: 80
      targetPort: 3000
      nodePort: 30080     # Exposed on every node at this port (30000-32767)
```

### LoadBalancer Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: public-api
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "nlb"
    service.beta.kubernetes.io/aws-load-balancer-scheme: "internet-facing"
spec:
  type: LoadBalancer
  selector:
    app: public-api
  ports:
    - port: 443
      targetPort: 8443
```

### ExternalName Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: database
spec:
  type: ExternalName
  externalName: mydb.abc123.eu-central-1.rds.amazonaws.com
```

Pods can now connect to `database.default.svc.cluster.local` — it resolves to the RDS endpoint.

---

## Gateway API

Gateway API manages external HTTP and HTTPS access to Services. A `GatewayClass` selects a controller, a `Gateway` defines infrastructure and listeners, and an `HTTPRoute` attaches application routing to a listener. This allows platform and application teams to manage their own resources.

### Route HTTP traffic with Envoy Gateway

Use a disposable cluster with access to `kubectl`. Install Envoy Gateway and its Gateway API CRDs using the [controller quickstart](https://gateway.envoyproxy.io/docs/tasks/quickstart/). From the quickstart manifest, apply only the `backend` ServiceAccount, Service, and Deployment in the `default` namespace. Use the GatewayClass, Gateway, and HTTPRoute below in place of the quickstart routing resources.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: GatewayClass
metadata:
  name: learning-gateway
spec:
  controllerName: gateway.envoyproxy.io/gatewayclass-controller
---
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: learning-gateway
  namespace: default
spec:
  gatewayClassName: learning-gateway
  listeners:
    - name: http
      port: 80
      protocol: HTTP
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: learning-route
  namespace: default
spec:
  parentRefs:
    - name: learning-gateway
      sectionName: http
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /api
      backendRefs:
        - name: backend
          port: 3000
```

Save the manifest as `learning-gateway.yaml`, then apply and inspect it:

```bash
kubectl apply -f learning-gateway.yaml
kubectl get gateway learning-gateway
kubectl describe httproute learning-route
```

Check for `Accepted=True` and `ResolvedRefs=True` on the route. Call `/api` on the Gateway address when it is reachable. On a local cluster without a load balancer, use the quickstart's port-forward method and select the generated Envoy Service with `gateway.envoyproxy.io/owning-gateway-name=learning-gateway`. Remove the example with `kubectl delete -f learning-gateway.yaml`.

### Existing Ingress deployments

The [Ingress API](https://kubernetes.io/docs/concepts/services-networking/ingress/) remains stable and is frozen. It still requires a maintained controller. The Kubernetes community's [Ingress NGINX controller](https://kubernetes.io/blog/2026/01/29/ingress-nginx-statement/) retired in March 2026. For new deployments, start with Gateway API and verify the chosen controller's conformance and feature support.

---

## NetworkPolicies

By default, all pod-to-pod traffic is allowed. NetworkPolicies act as firewall rules at the pod level.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: backend-policy
  namespace: production
spec:
  podSelector:
    matchLabels:
      app: backend
  policyTypes:
    - Ingress
    - Egress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: production
          podSelector:
            matchLabels:
              app: frontend
      ports:
        - protocol: TCP
          port: 8080
  egress:
    - to:
        - podSelector:
            matchLabels:
              app: database
      ports:
        - protocol: TCP
          port: 5432
    - to:                        # Allow DNS resolution
        - namespaceSelector: {}
          podSelector:
            matchLabels:
              k8s-app: kube-dns
      ports:
        - protocol: UDP
          port: 53
```

The source selectors belong to one `from` entry, so the inbound source must satisfy both selectors. Separate entries would permit either condition. [Kubernetes NetworkPolicies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

### Default Deny All (Best Practice for Production)

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-all
  namespace: production
spec:
  podSelector: {}           # Applies to all pods in namespace
  policyTypes:
    - Ingress
    - Egress
```

Then selectively allow traffic with additional policies.

> **Important:** NetworkPolicies require a CNI that supports them (Calico, Cilium). Flannel does not enforce NetworkPolicies.

---

## DNS in Kubernetes

CoreDNS runs as a Deployment in `kube-system` and provides cluster-internal DNS:

| Record Pattern | Resolves To |
|---------------|-------------|
| `{service}.{namespace}.svc.cluster.local` | Service ClusterIP |
| `{pod-ip-dashed}.{namespace}.pod.cluster.local` | Pod IP |
| `{pod-name}.{headless-svc}.{namespace}.svc.cluster.local` | Pod IP (StatefulSet) |

Within the same namespace, you can use just the service name: `backend-api` resolves to `backend-api.default.svc.cluster.local`.

### DNS Debugging

```bash
# Run a debug pod
kubectl run dns-debug --image=busybox:1.36 --rm -it -- nslookup backend-api

# Check CoreDNS pods
kubectl get pods -n kube-system -l k8s-app=kube-dns

# View CoreDNS ConfigMap
kubectl get configmap coredns -n kube-system -o yaml
```

---

## Service Mesh Basics

A service mesh adds observability, security, and traffic control at the network layer — without modifying application code.

| Feature | Without Mesh | With Mesh |
|---------|-------------|-----------|
| mTLS between services | Manual certificate management | Automatic, transparent |
| Traffic splitting | Application-level routing | Declarative traffic policies |
| Observability | Instrumentation in code | Automatic metrics, traces |
| Retries/timeouts | Code in every service | Mesh-level configuration |
| Circuit breaking | Library per language | Infrastructure-level |

### Popular Service Meshes

| Mesh | Proxy | Key Differentiator |
|------|-------|-------------------|
| **Istio** | Envoy sidecar | Full-featured, complex, industry standard |
| **Linkerd** | Rust-based sidecar | Lightweight, simple, fast |
| **Cilium Service Mesh** | eBPF (no sidecar) | Kernel-level, no sidecar overhead |
| **Consul Connect** | Envoy | HashiCorp ecosystem integration |

> **When to use a service mesh:** When you have many services needing mutual TLS, traffic control (canary deployments), or deep observability without code changes. For simple clusters (<10 services), it's often overhead.

---

## Key Takeaways

1. **Every pod gets its own IP** — the flat network model means no NAT between pods regardless of which node they're on.
2. **Services are the stable abstraction** — pods come and go, but Service IPs and DNS names are persistent.
3. **Use ClusterIP for internal, LoadBalancer for external** — NodePort is rarely appropriate in production.
4. **Gateway API routes external HTTP traffic** through listeners and routes. Use the frozen Ingress API with a maintained controller when supporting existing manifests.
5. **NetworkPolicies are essential for security** — start with deny-all, then whitelist necessary traffic.
6. **DNS is built-in** — service discovery is automatic via CoreDNS. Use service names, not IPs.
7. **Service meshes add power but complexity** — adopt them when you genuinely need mTLS, traffic splitting, or deep observability across many services.

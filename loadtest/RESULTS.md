# k6 Load Test Results

## Test Configuration
- Tool: k6 v2.3.0
- Target: Churn API `/predict`
- Duration: 1m 50s
- Virtual users: 5 → 10 → 15 → 0
- Maximum VUs: 15

## HTTP Results
- Total HTTP requests: 760
- Request rate: 6.87 requests/second
- HTTP failures: 0 (0%)
- Average response time: 69.79 ms
- Median response time: 29 ms
- p90 response time: 112.43 ms
- p95 response time: 160.45 ms
- Maximum response time: 3.27 s

## Checks
- Total checks: 1,520
- Successful checks: 100%
- Failed checks: 0
- HTTP status 200: Passed
- Prediction returned: Passed

## Thresholds
- `http_req_failed < 5%`: Passed (0%)
- `p(95) < 1000ms`: Passed (160.45ms)

## Kubernetes HPA Results
- CPU target: 50%
- Observed CPU utilization: 158%
- Minimum replicas: 1
- Maximum replicas: 3
- Replicas after load test: 3
- Ready Pods: 3/3
- Pod restarts: 0

## Resource Usage After Load Test
- Pod CPU usage: 242m, 158m, 237m
- Pod memory usage: 163Mi, 164Mi, 168Mi
- Minikube node memory: 1638Mi (43%)

## Conclusion
The load test passed both configured thresholds with zero failed HTTP
requests. Kubernetes HPA automatically scaled the Churn API deployment
from one replica to three replicas when CPU utilization exceeded the
configured 50% target.

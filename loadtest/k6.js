import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '30s', target: 5 },
    { duration: '30s', target: 10 },
    { duration: '30s', target: 15 },
    { duration: '20s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<1000'],
  },
};

export default function () {
  const url = __ENV.API_URL || 'http://localhost:8002';

  const payload = JSON.stringify({
    tenure_months: 3,
    monthly_charges: 95.5,
    contract: 'month-to-month',
    internet_service: 'fiber',
    support_calls: 4,
  });

  const params = {
    headers: { 'Content-Type': 'application/json' },
  };

  const response = http.post(`${url}/predict`, payload, params);

  check(response, {
    'status is 200': (r) => r.status === 200,
    'prediction returned': (r) => {
      try {
        return JSON.parse(r.body).churn_probability !== undefined;
      } catch (_) {
        return false;
      }
    },
  });

  sleep(1);
}

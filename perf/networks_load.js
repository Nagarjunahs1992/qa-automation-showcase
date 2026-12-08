// k6 load test: login once, then list + search networks under load.
// Run: k6 run perf/networks_load.js   (BASE_URL defaults to the local demo app)
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';

export const options = {
  stages: [
    { duration: '15s', target: 10 },
    { duration: '30s', target: 25 },
    { duration: '15s', target: 0 },
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],          // <1% errors
    http_req_duration: ['p(95)<300'],         // 95% of requests under 300 ms
  },
};

export function setup() {
  const r = http.post(`${BASE}/api/auth/login`, JSON.stringify({
    email: 'admin@netdash.demo', password: 'Demo@1234' }), { headers: { 'Content-Type': 'application/json' } });
  return { token: r.json('token') };
}

export default function (data) {
  const params = { headers: { Authorization: `Bearer ${data.token}` } };
  const list = http.get(`${BASE}/api/networks`, params);
  check(list, { 'list 200': (r) => r.status === 200 });
  const search = http.get(`${BASE}/api/networks?q=corp`, params);
  check(search, { 'search 200': (r) => r.status === 200, 'search finds Corp-HQ': (r) => r.body.includes('Corp-HQ') });
  sleep(1);
}

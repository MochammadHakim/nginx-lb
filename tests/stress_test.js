import http from 'k6/http';
import { check, sleep } from 'k6';

const port = __ENV.LAB_PORT || '8080';
const expectedLabId = __ENV.LAB_ID || 'DEMO';
const peakVUs = Number(__ENV.PEAK_VUS || '50');
if (!/^\d{1,5}$/.test(port) || Number(port) < 1 || Number(port) > 65535) {
  throw new Error('LAB_PORT must be a port number from 1 to 65535');
}
if (!Number.isInteger(peakVUs) || peakVUs < 1 || peakVUs > 130) {
  throw new Error('PEAK_VUS must be an integer from 1 to 130');
}
const url = 'http://127.0.0.1:' + port + '/work';

export const options = {
  stages: [
    { duration: '10s', target: Math.min(20, peakVUs) },
    { duration: '20s', target: peakVUs },
    { duration: '30s', target: peakVUs },
    { duration: '10s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<300'],
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
};

export default function () {
  const response = http.get(url);
  let body = {};
  if (response.status === 200) {
    try { body = response.json() || {}; } catch { /* count as failed checks */ }
  }
  check(response, {
    'status is 200': r => r.status === 200,
    'body names the serving replica': () => typeof body.served_by_container_id === 'string',
    'lab ID matches': () => body.lab_id === expectedLabId,
  });
  sleep(0.2);
}

"""Live regression against the running local demo. Creates fictitious test data."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import concurrent.futures
import importlib.util
import json
import time
import requests

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('prepare', ROOT / 'deploy/prepare_demo.py')
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)
checks = []


def call(method, path, token=None, **kwargs):
    headers = {'token': token} if token else {}
    response = prepare.HTTP.request(method, 'http://127.0.0.1' + path, headers=headers, timeout=40, **kwargs)
    response.raise_for_status()
    return response.json()


def check(name, condition):
    checks.append({'name': name, 'ok': bool(condition)})
    if not condition:
        raise AssertionError(name)
    print('PASS:', name, flush=True)


def ok(method, path, token=None, **kwargs):
    result = call(method, path, token, **kwargs)
    if result.get('code') != 200:
        raise AssertionError(path + ': ' + str(result.get('message')))
    return result.get('data')


def login(phone):
    data = ok('GET', '/api/msm/send/' + phone)
    check('Local OTP returned explicitly', data['demo'] and len(data['code']) == 6)
    wrong = '000000' if data['code'] != '000000' else '111111'
    check('Incorrect OTP rejected', call('POST', '/api/user/login', json={'phone': phone, 'code': wrong})['code'] != 200)
    token = ok('POST', '/api/user/login', json={'phone': phone, 'code': data['code']})['token']
    check('Consumed OTP cannot be replayed', call('POST', '/api/user/login', json={'phone': phone, 'code': data['code']})['code'] != 200)
    return token


def inventory(sid):
    return int(prepare.sql('SELECT available_number FROM schedule WHERE id=' + sid + ';'))


def wait_count(schedule_id, expected):
    for _ in range(40):
        row = ok('GET', '/api/hosp/hospital/getSchedule/' + schedule_id)
        if row['availableNumber'] == expected:
            return
        time.sleep(.25)
    raise AssertionError('Mongo inventory did not synchronize')


def main():
    manifest = json.loads((ROOT / '.local/demo-manifest.json').read_text(encoding='utf8'))
    a, b = login('13900000001'), login('13900000002')
    check('Malformed JWT rejected without server error', call('GET', '/api/user/patient/auth/findAll', 'invalid-token')['code'] != 200)
    patient = {'name': '回归演示人', 'certificatesType': '10', 'certificatesNo': 'DEMO-ONLY-0001',
               'sex': 1, 'birthdate': '2000-01-01', 'phone': '13900000001', 'isMarry': 0, 'isInsure': 0,
               'provinceCode': '110000', 'cityCode': '110100', 'districtCode': '110102', 'address': '虚构演示地址'}
    ok('POST', '/api/user/patient/auth/save', a, json=patient)
    pid = ok('GET', '/api/user/patient/auth/findAll', a)[-1]['id']
    for method, path, body in [
        ('GET', '/api/user/patient/auth/get/' + str(pid), None),
        ('POST', '/api/user/patient/auth/update', dict(patient, id=pid)),
        ('DELETE', '/api/user/patient/auth/remove/' + str(pid), None)]:
        check('Other user cannot ' + method + ' patient', call(method, path, b, **({'json': body} if body else {}))['code'] != 200)
    day = manifest['schedules'][0]['workDate']
    rows = ok('GET', '/api/hosp/hospital/auth/findScheduleList/DEMO_LOCAL/DEMO_INTERNAL/' + day, a)
    row = next(v for v in rows if v['hosScheduleId'] == manifest['schedules'][0]['hosScheduleId'])
    sid, hid = row['id'], row['hosScheduleId']
    base = '/api/order/orderInfo/auth/'
    before = inventory(hid)
    check('Other user cannot book with foreign patient', call('POST', base + 'submitOrder/' + sid + '/' + str(pid), b)['code'] != 200)
    oid = ok('POST', base + 'submitOrder/' + sid + '/' + str(pid), a)
    check('Booking decrements exactly one slot', inventory(hid) == before - 1)
    wait_count(sid, before - 1)
    order = ok('GET', base + 'getOrders/' + str(oid), a)
    check('Correct hospital schedule and fetch address', order['hosScheduleId'] == hid and '演示' in order['fetchAddress'])
    for path in ['getOrders/', 'cancelOrder/']:
        check('Other user cannot ' + path, call('GET', base + path + str(oid), b)['code'] != 200)
    orders = ok('GET', base + '1/100', b)['records']
    check('Order list restricted to owner', all(str(v['id']) != str(oid) for v in orders))
    check('Real payment unavailable in demo', call('GET', '/api/order/weixin/createNative/' + str(oid), a)['code'] != 200)
    ok('GET', base + 'cancelOrder/' + str(oid), a)
    check('Cancellation restores exactly one slot', inventory(hid) == before)
    wait_count(sid, before)
    ok('GET', base + 'cancelOrder/' + str(oid), a)
    check('Repeated cancellation does not add slots', inventory(hid) == before)
    # Force an authoritative hospital rejection after the portal insert, then verify rollback.
    previous_total = ok('GET', base + '1/100', a)['total']
    try:
        prepare.sql('UPDATE schedule SET status=0 WHERE id=' + hid + ';')
        check('Hospital rejection returned to caller', call('POST', base + 'submitOrder/' + sid + '/' + str(pid), a)['code'] != 200)
        check('Hospital rejection rolls back portal order', ok('GET', base + '1/100', a)['total'] == previous_total)
        check('Hospital rejection does not consume inventory', inventory(hid) == before)
    finally:
        prepare.sql('UPDATE schedule SET status=1 WHERE id=' + hid + ';')
    # The final afternoon fixture has one slot; exercise concurrent requests at the hospital authority.
    edge = manifest['schedules'][-1]
    settings = ok('GET', '/admin/hosp/hospitalSet/findAll')
    import hashlib
    sign = hashlib.md5(next(v['signKey'] for v in settings if v['hoscode'] == 'DEMO_LOCAL').encode()).hexdigest()
    parallel = manifest['schedules'][1]
    parallel_before = inventory(parallel['hosScheduleId'])
    parallel_params = {'hoscode': 'DEMO_LOCAL', 'depcode': 'DEMO_INTERNAL',
                       'hosScheduleId': parallel['hosScheduleId'], 'reserveDate': parallel['workDate'],
                       'reserveTime': '1', 'amount': '10.00', 'sign': sign}
    def parallel_submit(_):
        return requests.post('http://127.0.0.1:9998/order/submitOrder', data=parallel_params, timeout=30).json()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        parallel_results = list(pool.map(parallel_submit, range(2)))
    parallel_winners = [v for v in parallel_results if v['code'] == 200]
    try:
        check('Concurrent bookings receive distinct sequence numbers', len(parallel_winners) == 2 and
              len({v['data']['number'] for v in parallel_winners}) == 2)
        check('Concurrent bookings decrement exactly two slots', inventory(parallel['hosScheduleId']) == parallel_before - 2)
    finally:
        for winner in parallel_winners:
            requests.post('http://127.0.0.1:9998/order/updateCancelStatus', data={
                'hoscode': 'DEMO_LOCAL', 'hosRecordId': winner['data']['hosRecordId'], 'sign': sign}, timeout=30).raise_for_status()
    check('Concurrent test restores all its slots', inventory(parallel['hosScheduleId']) == parallel_before)
    params = {'hoscode': 'DEMO_LOCAL', 'depcode': 'DEMO_INTERNAL', 'hosScheduleId': edge['hosScheduleId'],
              'reserveDate': edge['workDate'], 'reserveTime': '1', 'amount': '10.00', 'sign': sign}
    def submit(_):
        return requests.post('http://127.0.0.1:9998/order/submitOrder', data=params, timeout=30).json()
    if inventory(edge['hosScheduleId']) == 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, range(2)))
        winners = [v for v in results if v['code'] == 200]
        check('Concurrent final-slot booking has exactly one winner', len(winners) == 1 and inventory(edge['hosScheduleId']) == 0)
        # Resynchronize portal to full hospital; rejected portal order must roll back its insert.
        prepare.main()
        rows = ok('GET', '/api/hosp/hospital/auth/findScheduleList/DEMO_LOCAL/DEMO_INTERNAL/' + edge['workDate'], a)
        edge_id = next(v['id'] for v in rows if v['hosScheduleId'] == edge['hosScheduleId'])
        count = ok('GET', base + '1/100', a)['total']
        check('Sold-out booking rejected', call('POST', base + 'submitOrder/' + edge_id + '/' + str(pid), a)['code'] != 200)
        check('Failed booking leaves no portal order', ok('GET', base + '1/100', a)['total'] == count)
        cancel = requests.post('http://127.0.0.1:9998/order/updateCancelStatus', data={
            'hoscode': 'DEMO_LOCAL', 'hosRecordId': winners[0]['data']['hosRecordId'], 'sign': sign}, timeout=30).json()
        check('Final-slot test restores its inventory', cancel['code'] == 200 and inventory(edge['hosScheduleId']) == 1)
        prepare.main()
    else:
        raise AssertionError('Final-slot fixture already in use; choose an unused demo fixture')
    # Remove only the fictitious patient created by this run. Cancelled order history stays inspectable.
    ok('DELETE', '/api/user/patient/auth/remove/' + str(pid), a)
    (ROOT / '.local/logs/demo-api-verification.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding='utf8')
    print('All', len(checks), 'live checks passed.')


if __name__ == '__main__':
    main()

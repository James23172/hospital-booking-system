"""Verify the expanded catalog and book/cancel a newly added clinic."""
import json
import prepare_demo as demo


def main():
    catalog = json.loads((demo.ROOT / 'yygh-vue-demo/yygh-site/assets/data/demo-catalog.json').read_text(encoding='utf8'))
    manifest = json.loads((demo.ROOT / '.local/demo-manifest.json').read_text(encoding='utf8'))
    departments = demo.api('GET', '/api/hosp/hospital/department/DEMO_LOCAL')
    visible_codes = {child['depcode'] for group in departments for child in group['children']}
    assert visible_codes == {department['code'] for department in catalog}
    fixtures = manifest['schedules'] + manifest['catalogSchedules']
    assert len(fixtures) == 168 and len({row['docname'] for row in fixtures}) == 12
    phone = '13900000004'
    otp = demo.api('GET', '/api/msm/send/' + phone)['code']
    token = demo.api('POST', '/api/user/login', json={'phone': phone, 'code': otp})['token']
    def api(method, path, **kwargs):
        return demo.api(method, path, headers={'token': token}, **kwargs)
    marker = 'DEMO-C-' + format(__import__('time').time_ns(), 'x')
    api('POST', '/api/user/patient/auth/save', json={
        'name': '新增科室测试人', 'certificatesType': '10', 'certificatesNo': marker,
        'sex': 1, 'birthdate': '2000-06-15', 'phone': phone, 'isMarry': 0, 'isInsure': 0,
        'provinceCode': '110000', 'cityCode': '110100', 'districtCode': '110102', 'address': '虚构测试地址'})
    patient = next(row for row in api('GET', '/api/user/patient/auth/findAll') if row['certificatesNo'] == marker)
    fixture = next(row for row in fixtures if row['depcode'] == 'DEMO_EYE' and row['workTime'] == 0)
    rows = api('GET', '/api/hosp/hospital/auth/findScheduleList/DEMO_LOCAL/DEMO_EYE/' + fixture['workDate'])
    schedule = next(row for row in rows if row['hosScheduleId'] == fixture['hosScheduleId'])
    order_id = None
    try:
        order_id = api('POST', '/api/order/orderInfo/auth/submitOrder/' + schedule['id'] + '/' + str(patient['id']))
        order = api('GET', '/api/order/orderInfo/auth/getOrders/' + str(order_id))
        assert order['depname'] == '眼科演示门诊' and float(order['amount']) == 40
        booked = demo.sql('SELECT available_number FROM schedule WHERE id=' + fixture['hosScheduleId'] + ';')
        assert int(booked) == schedule['availableNumber'] - 1
        demo.main()
        assert demo.sql('SELECT available_number FROM schedule WHERE id=' + fixture['hosScheduleId'] + ';') == booked
        refreshed = api('GET', '/api/hosp/hospital/getSchedule/' + schedule['id'])
        assert refreshed['availableNumber'] == int(booked)
    finally:
        if order_id:
            api('GET', '/api/order/orderInfo/auth/cancelOrder/' + str(order_id))
        api('DELETE', '/api/user/patient/auth/remove/' + str(patient['id']))
    assert int(demo.sql('SELECT available_number FROM schedule WHERE id=' + fixture['hosScheduleId'] + ';')) == schedule['availableNumber']
    result = {'departments': 6, 'doctors': 12, 'futureSchedules': 168,
              'newClinicBookingAndCancellation': True, 'reinitializationPreservesBookedInventory': True}
    (demo.ROOT / '.local/logs/demo-catalog-verification.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print('PASS: expanded catalog, new-clinic booking/cancellation, and initialization preserves bookings')


if __name__ == '__main__':
    main()

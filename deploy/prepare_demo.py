"""Create future local-demo schedules without resetting existing bookings.

Run from the repository root after Start-Local.ps1. Uses only the isolated
project MySQL on port 8081, never the user's MySQL on port 3306.
"""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import subprocess
import requests

ROOT = Path(__file__).resolve().parents[1]
HTTP = requests.Session()
HTTP.trust_env = False
CODE, DEPT = 'DEMO_LOCAL', 'DEMO_INTERNAL'


def api(method, path, **kwargs):
    response = HTTP.request(method, 'http://127.0.0.1' + path, timeout=30, **kwargs)
    response.raise_for_status()
    result = response.json()
    if result.get('code') != 200:
        raise RuntimeError(path + ': ' + str(result.get('message')))
    return result.get('data')


def sql(statement, database='yygh_manage'):
    assert database in ('yygh_manage', 'yygh_order')
    env = os.environ.copy()
    env['MYSQL_PWD'] = env.get('HOSPITAL_DEMO_MYSQL_PASSWORD', 'admin')
    result = subprocess.run([
        r'C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe',
        '--host=127.0.0.1', '--port=8081', '--user=root', '--default-character-set=utf8mb4',
        '--batch', '--skip-column-names', database],
        input=statement, encoding='utf-8', capture_output=True, env=env, check=True)
    return result.stdout.strip()


def main():
    sequence_index = sql("SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema='yygh_manage' "
                         "AND table_name='order_info' AND index_name='idx_schedule_number';")
    if sequence_index == '0':
        try:
            sql('ALTER TABLE order_info ADD INDEX idx_schedule_number(schedule_id,number);')
        except subprocess.CalledProcessError as error:
            if 'ERROR 1061' not in error.stderr:
                raise
    # Original SQL omitted the portal Mongo schedule ID used by the Java model.
    column = sql("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema='yygh_order' "
                 "AND table_name='order_info' AND column_name='schedule_id';", 'yygh_order')
    if column == '0':
        try:
            sql('ALTER TABLE order_info ADD COLUMN schedule_id varchar(50) DEFAULT NULL, '
                'ADD INDEX idx_schedule_id(schedule_id);', 'yygh_order')
        except subprocess.CalledProcessError as error:
            if 'ERROR 1060' not in error.stderr:
                raise
    settings = api('GET', '/admin/hosp/hospitalSet/findAll')
    setting = next((v for v in settings if v['hoscode'] == CODE), None)
    if setting is None:
        api('POST', '/admin/hosp/hospitalSet/saveHospitalSet', json={
            'hosname': '本地演示医院', 'hoscode': CODE, 'apiUrl': 'http://127.0.0.1:9998'})
        setting = next(v for v in api('GET', '/admin/hosp/hospitalSet/findAll') if v['hoscode'] == CODE)
    key = setting['signKey']
    sign = hashlib.md5(key.encode()).hexdigest()
    # The simulator supports one hospital configuration. Refuse to replace other data.
    existing = sql('SELECT hoscode FROM hospital_set WHERE id=1 AND is_deleted=0;')
    if existing and existing != CODE:
        raise RuntimeError('Simulator already configured for another hospital; left unchanged')
    assert key.isalnum()
    sql("INSERT INTO hospital_set(id,hoscode,sign_key,api_url) VALUES(1,'DEMO_LOCAL','" + key +
        "','http://127.0.0.1') ON DUPLICATE KEY UPDATE sign_key=VALUES(sign_key),api_url=VALUES(api_url);")
    hospital = {
        'hoscode': CODE, 'hosname': '本地演示医院', 'hostype': '1',
        'provinceCode': '110000', 'cityCode': '110100', 'districtCode': '110102',
        'address': '虚构演示院区 · 门诊服务中心',
        'intro': '本地演示医院是用于学习预约挂号业务的虚构综合门诊，设有全科、内科、外科、儿科、口腔和眼科六个科室。\n演示提供12位虚构医生的普通门诊与专家门诊，支持未来7天上午、下午号源查询，就诊人管理、挂号、订单查询与取消退号。\n门诊布局：一层全科与儿科，二层内科与外科，三层口腔与眼科。所有姓名、地址、费用和排班仅供演示，不提供真实诊疗。',
        'logoData': 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0JkAAAAASUVORK5CYII=',
        'route': '虚构演示院区，无实际交通路线。演示流程：登录 → 生成测试就诊人 → 选择科室与日期 → 确认挂号 → 查看订单或取消。上午取号时间展示为09:00前，下午为14:00前，无需到院。',
        'bookingRule': json.dumps({'cycle': 8, 'releaseTime': '00:00', 'stopTime': '23:59',
                                   'quitDay': 0, 'quitTime': '23:59',
                                   'rule': ['每天00:00展示未来7天排班，分上午与下午两个时段。', '请选择就诊人后提交；预约后号源减少，取消后号源退回。', '演示订单无需支付，界面费用仅用于展示不同门诊。', '就诊当日23:59前可取消，所有操作仅在本机模拟。', '请通过一键生成按钮填写虚构测试信息。']}, ensure_ascii=False),
        'sign': sign}
    api('POST', '/api/hosp/saveHospital', data=hospital)
    hospitals = api('GET', '/admin/hosp/hospital/list/1/100')['content']
    hospital_id = next(v['id'] for v in hospitals if v['hoscode'] == CODE)
    api('GET', '/admin/hosp/hospital/updateHospStatus/' + hospital_id + '/1')
    api('POST', '/api/hosp/saveDepartment', data={
        'hoscode': CODE, 'depcode': DEPT, 'depname': '全科演示门诊',
        'bigcode': 'DEMO', 'bigname': '演示科室', 'intro': '模拟挂号流程', 'sign': sign})
    today = datetime.now(timezone(timedelta(hours=8))).date()
    schedules = []
    for offset in range(1, 8):
        day = today + timedelta(days=offset)
        for period in (0, 1):
            sid = '70' + day.strftime('%Y%m%d') + str(period)
            capacity = 1 if offset == 7 and period == 1 else 3
            sql("INSERT IGNORE INTO schedule(id,hoscode,depcode,title,docname,skill,work_date,work_time,"
                "reserved_number,available_number,amount,status) VALUES(" + sid + ",'DEMO_LOCAL',"
                "'DEMO_INTERNAL','演示医师','演示医生','模拟挂号，无真实诊疗','" + str(day) + "'," +
                str(period) + ',' + str(capacity) + ',' + str(capacity) + ',10,1);')
            counts = sql('SELECT reserved_number,available_number FROM schedule WHERE id=' + sid + ';').split('\t')
            data = {'hoscode': CODE, 'depcode': DEPT, 'hosScheduleId': sid,
                    'title': '演示医师', 'docname': '演示医生', 'skill': '模拟挂号，无真实诊疗',
                    'workDate': str(day), 'workTime': period, 'reservedNumber': int(counts[0]),
                    'availableNumber': int(counts[1]), 'amount': '10.00', 'status': 1, 'sign': sign}
            api('POST', '/api/hosp/saveSchedule', data=data)
            schedules.append({k: v for k, v in data.items() if k != 'sign'})
    catalog = json.loads((ROOT / 'yygh-vue-demo/yygh-site/assets/data/demo-catalog.json').read_text(encoding='utf8'))
    extra_schedules = []
    for dept_index, dept in enumerate(catalog):
        api('POST', '/api/hosp/saveDepartment', data={
            'hoscode': CODE, 'depcode': dept['code'], 'depname': dept['name'],
            'bigcode': 'DEMO_' + str(dept_index if dept_index < 3 else 3),
            'bigname': dept['group'], 'intro': dept['intro'] + ' 接诊位置：' + dept['location'], 'sign': sign})
        for doctor_index, doctor in enumerate(dept['doctors']):
            if dept_index == 0 and doctor_index == 0:
                continue  # Keep the original demo fixture IDs, orders and inventory intact.
            for offset in range(1, 8):
                day = today + timedelta(days=offset)
                for period in (0, 1):
                    sid = '71' + str(dept_index) + str(doctor_index) + day.strftime('%Y%m%d') + str(period)
                    capacity = 4 + (dept_index + doctor_index + period) % 5
                    # Numeric IDs and static catalog strings only; escape SQL string literals explicitly.
                    values = [CODE, dept['code'], doctor['title'], doctor['name'],
                              doctor['skill'] + ' 接诊位置：' + dept['location'], str(day)]
                    quoted = ["'" + value.replace("'", "''") + "'" for value in values]
                    sql('INSERT IGNORE INTO schedule(id,hoscode,depcode,title,docname,skill,work_date,work_time,'
                        'reserved_number,available_number,amount,status) VALUES(' + sid + ',' + ','.join(quoted) + ',' +
                        ','.join(map(str, [period, capacity, capacity, doctor['amount'], 1])) + ');')
                    counts = sql('SELECT reserved_number,available_number FROM schedule WHERE id=' + sid + ';').split('\t')
                    data = {'hoscode': CODE, 'depcode': dept['code'], 'hosScheduleId': sid,
                            'title': doctor['title'], 'docname': doctor['name'],
                            'skill': values[4], 'workDate': str(day), 'workTime': period,
                            'reservedNumber': int(counts[0]), 'availableNumber': int(counts[1]),
                            'amount': str(doctor['amount']), 'status': 1, 'sign': sign}
                    api('POST', '/api/hosp/saveSchedule', data=data)
                    extra_schedules.append({k: v for k, v in data.items() if k != 'sign'})
    manifest = {'hospitalId': hospital_id, 'hoscode': CODE, 'depcode': DEPT,
                'generatedDate': str(today), 'schedules': schedules, 'catalogSchedules': extra_schedules}
    (ROOT / '.local/demo-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Demo hospital ready; 6 departments, 12 doctors,', len(schedules) + len(extra_schedules), 'future schedules; existing bookings preserved.')


if __name__ == '__main__':
    main()

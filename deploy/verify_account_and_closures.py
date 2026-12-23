"""Live ownership and real closure-record checks; restores the temporary fixture."""
import json
import prepare_demo as demo
from playwright.sync_api import sync_playwright


def login(phone):
    code = demo.api('GET', '/api/msm/send/' + phone)['code']
    return demo.api('POST', '/api/user/login', json={'phone': phone, 'code': code})['token']


def main():
    a, b = login('13900000005'), login('13900000002')
    def api(method, path, token=a, **kwargs):
        return demo.api(method, path, headers={'token': token}, **kwargs)
    own = api('GET', '/api/user/auth/getUserInfo')
    other = api('GET', '/api/user/auth/getUserInfo', b)
    updated = api('POST', '/api/user/auth/updateBasic', json={
        'nickName': '本地演示账号', 'userId': str(other['id']), 'phone': '13999999999', 'authStatus': '2'})
    assert updated['id'] == own['id'] and updated['phone'] == own['phone'] and updated['authStatus'] == own['authStatus']
    assert api('GET', '/api/user/auth/getUserInfo', b)['nickName'] == other['nickName']
    for nickname in ('', 'x' * 31):
        result = demo.HTTP.post('http://127.0.0.1/api/user/auth/updateBasic', headers={'token': a}, json={'nickName': nickname}, timeout=15).json()
        assert result['code'] != 200
    manifest = json.loads((demo.ROOT / '.local/demo-manifest.json').read_text(encoding='utf8'))
    fixture = dict(next(row for row in reversed(manifest['catalogSchedules']) if row['depcode'] == 'DEMO_EYE'))
    counts = demo.sql('SELECT reserved_number,available_number FROM schedule WHERE id=' + fixture['hosScheduleId'] + ';').split('\t')
    fixture.update(reservedNumber=int(counts[0]), availableNumber=int(counts[1]))
    try:
        demo.api('POST', '/api/hosp/saveSchedule', data=dict(fixture, status=-1))
        stopped = demo.api('GET', '/api/hosp/hospital/closedSchedules/DEMO_LOCAL')
        assert any(row['hosScheduleId'] == fixture['hosScheduleId'] for row in stopped)
        assert demo.api('GET', '/api/hosp/hospital/closedSchedules/UNKNOWN') == []
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='msedge', headless=True)
            page = browser.new_page(viewport={'width': 1440, 'height': 1000})
            page.goto('http://localhost:3000/hospital/closures/DEMO_LOCAL', wait_until='domcontentloaded')
            page.locator('.el-table').get_by_text(fixture['docname'], exact=True).first.wait_for()
            page.screenshot(path=str(demo.ROOT / '.local/logs/actual-closure-record.png'), full_page=True)
            browser.close()
    finally:
        demo.api('POST', '/api/hosp/saveSchedule', data=fixture)
    assert demo.sql('SELECT reserved_number,available_number FROM schedule WHERE id=' + fixture['hosScheduleId'] + ';').split('\t') == counts
    result = {'nicknameScopedToOwner': True, 'extraFieldsIgnored': True, 'invalidNicknameRejected': True,
              'actualClosureVisibleInAPIAndBrowser': True, 'fixtureRestoredWithoutChangingInventory': True}
    (demo.ROOT / '.local/logs/account-closures-verification.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print('PASS: account ownership, nickname validation, actual stopped schedule displayed and restored')


if __name__ == '__main__':
    main()

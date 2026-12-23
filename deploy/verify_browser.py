"""Exercise real local-demo UI using Edge; no token/cookie injection."""
from pathlib import Path
import json
import re
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / '.local/logs'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='msedge', headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1100})
        page.set_default_timeout(30000)
        errors = []
        save_requests = []
        page.on('request', lambda request: save_requests.append(request.url) if '/api/user/patient/auth/save' in request.url else None)
        page.on('pageerror', lambda e: errors.append(str(e)))
        # Source images are optional remote decoration; keep the local demonstration deterministic.
        page.route(re.compile(r'https?://(?:img\.114yygh\.com|res\.wx\.qq\.com)/'), lambda route: route.abort())
        try:
            page.goto('http://localhost:3000/', wait_until='domcontentloaded', timeout=120000)
            assert page.locator('.demo-department-card').count() == 6
            assert page.locator('.demo-doctor-card').count() == 6
            page.screenshot(path=str(LOG / 'demo-enriched-home.png'), full_page=True)
            page.get_by_text('登录/注册', exact=True).click()
            page.get_by_placeholder('请输入您的手机号').fill('13900000003')
            page.get_by_text('获取验证码', exact=True).click()
            tip = page.get_by_text(re.compile(r'演示验证码：\d{6}'))
            tip.wait_for()
            otp = re.search(r'\d{6}', tip.inner_text()).group(0)
            page.get_by_placeholder('请输入验证码').fill(otp)
            page.get_by_text('马上登录', exact=True).click()
            page.get_by_text('13900000003', exact=True).first.wait_for()
            print('PASS: browser OTP login', flush=True)
            page.goto('http://localhost:3000/patient/add', wait_until='domcontentloaded')
            generator = page.get_by_role('button', name='一键生成测试信息', exact=True)
            generator.wait_for(timeout=5000)
            generator.click()
            name_input = page.get_by_placeholder('请输入真实姓名全称')
            page.wait_for_function("document.querySelector('input[placeholder=\"请输入证件号码\"]').value.startsWith('DEMO-')")
            first_certificate = page.get_by_placeholder('请输入证件号码').input_value()
            generator.click()
            page.wait_for_function("(old) => document.querySelector('input[placeholder=\"请输入证件号码\"]').value === old", arg=first_certificate)
            patient_name = name_input.input_value()
            assert patient_name.startswith('测试就诊人')
            assert page.get_by_placeholder('请输入手机号码', exact=True).input_value()
            assert page.get_by_placeholder('应公安机关要求，请填写现真实住址').input_value()
            assert page.locator('.el-cascader input').input_value(), 'Generated address must be visible'
            assert not save_requests, 'Generation must not create a patient automatically'
            page.screenshot(path=str(LOG / 'demo-generated-patient.png'), full_page=True)
            print('PASS: generated complete fictitious patient, reused shared identity without saving', flush=True)
            page.get_by_text('保存', exact=True).click()
            page.wait_for_url('**/patient')
            page.get_by_text(patient_name, exact=True).first.wait_for()
            assert len(save_requests) == 1
            page.locator('.patient-card').filter(has_text=patient_name).get_by_text('查看详情', exact=False).click()
            page.get_by_role('button', name='修改就诊人', exact=True).click()
            page.wait_for_url('**/patient/add?id=*')
            assert page.get_by_role('button', name='一键生成测试信息', exact=True).count() == 0
            print('PASS: browser adds patient; existing patient edit hides generator', flush=True)
            page.goto('http://localhost:3000/hospital/DEMO_LOCAL', wait_until='domcontentloaded')
            page.get_by_text('全科演示门诊', exact=True).click()
            page.wait_for_url('**/hospital/schedule?**')
            # Date index 1 is tomorrow, the first populated fixture.
            page.locator('.calendar-list .calendar-item').count()  # selectors below follow source date wrappers
            print('Schedule URL reached', flush=True)
            page.screenshot(path=str(LOG / 'demo-browser-schedule.png'), full_page=True)
            (LOG / 'demo-browser-dom.html').write_text(page.content(), encoding='utf8')
            # Choose tomorrow through the date labels rendered by the real schedule view.
            manifest = json.loads((ROOT / '.local/demo-manifest.json').read_text(encoding='utf8'))
            tomorrow = manifest['schedules'][0]['workDate']
            month_day = tomorrow[5:]
            page.get_by_text(tomorrow, exact=True).first.click()
            page.locator('.v-button').filter(has_text=re.compile(r'剩余|预约|挂号')).first.click()
            page.wait_for_url('**/hospital/booking?**')
            page.get_by_text(patient_name, exact=True).first.wait_for()
            page.get_by_text('演示医生', exact=True).wait_for()
            page.get_by_text('确认挂号', exact=True).click()
            page.wait_for_url('**/order/show?orderId=*')
            page.locator('.status-wrapper').filter(has_text='模拟预约成功（无需支付）').wait_for()
            page.screenshot(path=str(LOG / 'demo-booking-success.png'), full_page=True)
            print('PASS: browser booking and order detail', flush=True)
            page.get_by_text('取消预约', exact=True).click()
            page.get_by_role('button', name='确定', exact=True).click()
            page.get_by_text('已取消', exact=False).first.wait_for()
            page.locator('.el-message-box__wrapper').wait_for(state='hidden')
            page.screenshot(path=str(LOG / 'demo-cancelled.png'), full_page=True)
            assert not errors, errors
            (LOG / 'demo-browser-verification.json').write_text(json.dumps({
                'passed': True, 'steps': ['OTP login', 'add patient', 'select department and date',
                                         'book', 'view order', 'cancel'], 'pageErrors': errors}, ensure_ascii=False, indent=2), encoding='utf8')
            print('PASS: complete browser flow, no uncaught page errors', flush=True)
        except Exception:
            page.screenshot(path=str(LOG / 'demo-browser-failure.png'), full_page=True)
            (LOG / 'demo-browser-dom.html').write_text(page.content(), encoding='utf8')
            print('Page URL:', page.url, 'Page errors:', errors, flush=True)
            raise
        finally:
            browser.close()


if __name__ == '__main__':
    main()

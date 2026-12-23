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
            page.get_by_placeholder('请输入您的手机号').fill('13900000005')
            page.get_by_text('获取验证码', exact=True).click()
            tip = page.get_by_text(re.compile(r'演示验证码：\d{6}'))
            tip.wait_for()
            otp = re.search(r'\d{6}', tip.inner_text()).group(0)
            page.get_by_placeholder('请输入验证码').fill(otp)
            page.get_by_text('马上登录', exact=True).click()
            page.wait_for_function("document.cookie.includes('token=')")
            print('PASS: browser OTP login', flush=True)
            page.get_by_role('navigation', name='常用导航').get_by_text('实名认证', exact=True).click()
            page.wait_for_url('http://localhost:3000/user', wait_until='domcontentloaded')
            page.get_by_role('button', name='生成相同测试信息', exact=True).click(timeout=5000)
            page.get_by_text('共享测试信息已填入', exact=True).wait_for()
            page.wait_for_function("document.querySelector('input[placeholder=\"请输入联系人证件号码\"]').value.startsWith('DEMO-')")
            name = page.get_by_placeholder('请输入联系人姓名全称').input_value()
            certificate = page.get_by_placeholder('请输入联系人证件号码').input_value()
            assert certificate.startswith('DEMO-')
            page.screenshot(path=str(LOG / 'shared-auth-identity.png'), full_page=True)
            page.get_by_text('提交', exact=True).click()
            page.locator('.auth-status').filter(has_text='模拟资料已提交').wait_for()
            page.get_by_role('navigation', name='常用导航').get_by_text('就诊人管理', exact=True).click()
            page.wait_for_url('http://localhost:3000/patient', wait_until='domcontentloaded')
            page.locator('.item-add-wrapper').click()
            page.wait_for_url('**/patient/add', wait_until='domcontentloaded')
            page.get_by_role('button', name='一键生成测试信息', exact=True).click()
            page.wait_for_function("document.querySelector('input[placeholder=\"请输入证件号码\"]').value.startsWith('DEMO-')")
            assert page.get_by_placeholder('请输入真实姓名全称').input_value() == name
            assert page.get_by_placeholder('请输入证件号码').input_value() == certificate
            page.get_by_role('navigation', name='常用导航').get_by_text('首页', exact=True).click()
            page.wait_for_url('http://localhost:3000/', wait_until='domcontentloaded')
            search = page.locator('.hospital-search-widget').first
            search.get_by_placeholder('输入医院名称，支持子串匹配').fill('演示')
            search.locator('.hospital-search-result').get_by_text('本地演示医院', exact=True).wait_for()
            page.screenshot(path=str(LOG / 'substring-hospital-search.png'), full_page=True)
            search.get_by_placeholder('输入医院名称，支持子串匹配').fill('不存在医院XYZ')
            search.get_by_text('没有匹配的医院', exact=False).wait_for()
            search.get_by_placeholder('输入医院名称，支持子串匹配').fill('协和')
            search.locator('.hospital-search-result').get_by_text('北京协和医院', exact=True).wait_for()
            search.get_by_placeholder('输入医院名称，支持子串匹配').fill('')
            main_search = page.locator('.hospital-search-widget').nth(1)
            main_search.get_by_placeholder('输入医院名称，支持子串匹配').fill('演示')
            main_search.locator('.hospital-search-result').get_by_text('本地演示医院', exact=True).wait_for()
            page.locator('.hospital-list').get_by_text('本地演示医院', exact=True).wait_for()
            assert page.locator('.hospital-list').get_by_text('北京协和医院', exact=True).count() == 0
            main_search.get_by_placeholder('输入医院名称，支持子串匹配').fill('')
            page.locator('.hospital-list').get_by_text('北京协和医院', exact=True).wait_for()
            page.get_by_role('navigation', name='常用导航').get_by_text('账号信息', exact=True).click()
            page.wait_for_url('http://localhost:3000/account', wait_until='domcontentloaded')
            page.get_by_placeholder('请输入昵称').fill('本地演示账号')
            page.get_by_role('button', name='保存昵称', exact=True).click()
            page.get_by_text('昵称已保存', exact=False).wait_for()
            page.reload(wait_until='domcontentloaded')
            page.get_by_placeholder('请输入昵称').wait_for()
            page.wait_for_function("document.querySelector('input[placeholder=\"请输入昵称\"]').value === '本地演示账号'")
            page.get_by_role('navigation', name='常用导航').get_by_text('意见反馈', exact=True).click()
            page.wait_for_url('http://localhost:3000/feedback', wait_until='domcontentloaded')
            page.get_by_placeholder('描述你遇到的问题或建议').fill('测试反馈：演示导航和搜索已经补齐')
            page.get_by_role('button', name='保存反馈到本机', exact=True).click()
            page.locator('.feedback-history').get_by_text('测试反馈：演示导航和搜索已经补齐', exact=True).first.wait_for()
            page.get_by_role('navigation', name='常用导航').get_by_text('帮助中心', exact=True).click()
            page.wait_for_url('http://localhost:3000/help', wait_until='domcontentloaded')
            page.get_by_text('如何完成模拟挂号', exact=False).wait_for()
            page.screenshot(path=str(LOG / 'completed-pages.png'), full_page=True)
            assert not errors, errors
            print('PASS: shared identity, simulated auth submission, navigation, substring search, nickname persistence, local feedback, help', flush=True)
        except Exception:
            page.screenshot(path=str(LOG / 'demo-browser-failure.png'), full_page=True)
            (LOG / 'demo-browser-dom.html').write_text(page.content(), encoding='utf8')
            print('Page URL:', page.url, 'Page errors:', errors, flush=True)
            raise
        finally:
            browser.close()


if __name__ == '__main__':
    main()

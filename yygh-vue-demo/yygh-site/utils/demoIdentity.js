import userInfoApi from '@/api/userInfo'

// One fictitious identity per signed-in account in this browser, shared by both forms.
export async function demoAccountKey() {
  if (!process.client) return null
  const response = await userInfoApi.getUserInfo()
  return response.data && response.data.id ? String(response.data.id) : null
}

export async function demoIdentity(regenerate = false) {
  const account = await demoAccountKey()
  if (!process.env.localDemo || !account) throw new Error('请先登录本地演示账号')
  const key = 'yygh:demo-identity:' + account
  if (!regenerate) {
    try {
      const cached = JSON.parse(localStorage.getItem(key))
      if (cached && cached.certificatesNo.startsWith('DEMO-')) return cached
    } catch (_) { /* A damaged local cache can be regenerated. */ }
  }
  const random = window.crypto.getRandomValues(new Uint32Array(1))[0]
  const suffix = String(random % 10000).padStart(4, '0')
  const identity = {
    name: '测试就诊人' + suffix, certificatesType: '10',
    certificatesNo: 'DEMO-' + Date.now().toString(36).toUpperCase() + '-' + random.toString(16).toUpperCase(),
    sex: random % 2, birthdate: '2000-06-15', phone: '1390000' + suffix,
    contactsName: '测试联系人', contactsCertificatesType: '10', contactsPhone: '1380000' + suffix,
    address: '虚构演示小区 ' + suffix + '号（测试地址）'
  }
  identity.contactsCertificatesNo = identity.certificatesNo + '-C'
  localStorage.setItem(key, JSON.stringify(identity))
  return identity
}

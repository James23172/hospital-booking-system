import axios from 'axios'
import { Message } from 'element-ui'
import cookie from 'js-cookie'
const service = axios.create({ baseURL: 'http://localhost', timeout: 15000 })
function notify(message) { if (process.client) Message({ message, type: 'error', duration: 4000 }) }
service.interceptors.request.use(config => {
  if (cookie.get('token')) config.headers.token = cookie.get('token')
  return config
})
service.interceptors.response.use(response => {
  const result = response.data
  if (result.code === 200) return result
  const message = result.message || '请求失败，请稍后重试'
  if (result.code === 208 || result.code === 214) {
    cookie.remove('token'); cookie.remove('name')
    if (process.client && window.loginEvent) window.loginEvent.$emit('loginDialogEvent')
  }
  notify(message)
  return Promise.reject(new Error(message))
}, error => {
  const message = (error.response && error.response.data && error.response.data.message) || '服务暂不可用，请稍后重试'
  notify(message)
  return Promise.reject(new Error(message))
})
export default service

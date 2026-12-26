/** 跨组件共享状态：登录用户、选中序列、分析输入、方案计数与轻提示。 */
import { reactive } from 'vue'

export const store = reactive({
  user: JSON.parse(localStorage.getItem('bsv_user') || 'null'),
  selected: new Set(),
  analysisInput: [],
  planCount: 0,
  toastText: '',
  toastVisible: false,
  _timer: null,
})

export function setSession(user, token) {
  store.user = user
  localStorage.setItem('bsv_token', token)
  localStorage.setItem('bsv_user', JSON.stringify(user))
}

export function clearSession() {
  store.user = null
  localStorage.removeItem('bsv_token')
  localStorage.removeItem('bsv_user')
}

export function toast(msg) {
  store.toastText = msg
  store.toastVisible = true
  clearTimeout(store._timer)
  store._timer = setTimeout(() => { store.toastVisible = false }, 2600)
}

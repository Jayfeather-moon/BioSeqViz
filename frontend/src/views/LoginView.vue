<template>
  <div class="auth-wrap">
    <div class="auth-card">
      <h2>登录 BioSeqViz</h2>
      <p class="tip">演示账号 demo / demo123456；支持注册新账号以管理个人收藏与分析方案</p>
      <div class="field"><label>用户名</label><input v-model="username" placeholder="请输入用户名" @keyup.enter="submit('login')"></div>
      <div class="field"><label>密码</label><input v-model="password" type="password" placeholder="不少于 6 位" @keyup.enter="submit('login')"></div>
      <div class="err">{{ error }}</div>
      <div style="display:flex;gap:8px">
        <button class="btn full" :disabled="loading" @click="submit('login')">登录</button>
        <button class="btn ghost full" :disabled="loading" @click="submit('register')">注册</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import { setSession, toast } from '../store'

const username = ref('demo')
const password = ref('demo123456')
const error = ref('')
const loading = ref(false)
const router = useRouter()

async function submit(mode) {
  error.value = ''
  loading.value = true
  try {
    const data = mode === 'login'
      ? await api.login(username.value, password.value)
      : await api.register(username.value, password.value)
    setSession(data.user, data.token)
    toast(mode === 'login' ? '登录成功' : '注册成功')
    router.push('/')
  } catch (e) {
    error.value = e.response?.data?.error || '请求失败，请检查后端服务'
  } finally {
    loading.value = false
  }
}
</script>

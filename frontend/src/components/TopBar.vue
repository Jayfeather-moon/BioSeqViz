<template>
  <div class="topbar">
    <div class="brand" @click="$router.push('/')">
      <div class="logo">B</div>
      <div><h1>BioSeqViz</h1><span>生物信息序列注释与可视化分析平台</span></div>
    </div>
    <div class="nav">
      <router-link to="/" exact-active-class="on">序列资产库</router-link>
      <a @click="focusWorkbench">分析工作台</a>
      <router-link to="/collections" active-class="on">我的收藏</router-link>
      <router-link to="/history" active-class="on">方案历史 <span>({{ store.planCount }})</span></router-link>
    </div>
    <div class="user">
      <template v-if="store.user">
        <div class="avatar">{{ store.user.username.slice(0, 1).toUpperCase() }}</div>
        <span>{{ store.user.username }}</span>
        <button class="btn ghost sm" @click="logout">退出</button>
      </template>
      <button v-else class="btn sm" @click="$router.push('/login')">登录 / 注册</button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import { clearSession, store, toast } from '../store'

const router = useRouter()
function focusWorkbench() {
  if (router.currentRoute.value.path !== '/') router.push('/')
}
function logout() {
  clearSession()
  toast('已退出登录')
  if (router.currentRoute.value.path !== '/') router.push('/')
}
</script>

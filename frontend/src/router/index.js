import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '../views/MainLayout.vue'
import AnalysisWorkbench from '../views/AnalysisWorkbench.vue'
import CollectionsView from '../views/CollectionsView.vue'
import HistoryView from '../views/HistoryView.vue'
import LoginView from '../views/LoginView.vue'

const routes = [
  {
    path: '/',
    component: MainLayout,
    children: [
      { path: '', component: AnalysisWorkbench, meta: { title: '序列资产库' } },
      { path: 'collections', component: CollectionsView, meta: { title: '我的收藏' } },
      { path: 'history', component: HistoryView, meta: { title: '方案历史' } },
    ],
  },
  { path: '/login', component: LoginView, meta: { title: '登录' } },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})

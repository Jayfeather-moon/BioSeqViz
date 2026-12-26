<template>
  <div class="input-bar">
    <span class="lb">当前分析输入</span>
    <div class="input-pills">
      <span v-if="!store.analysisInput.length" class="empty-in">尚未送入序列 — 请从左侧勾选并送入，或直接使用示例数据</span>
      <span v-for="s in store.analysisInput" :key="s.id" class="pill">{{ s.gene_name }} · {{ s.accession }}</span>
    </div>
    <button class="btn ghost sm" @click="loadDemo">载入示例集</button>
    <button v-if="store.analysisInput.length" class="btn ghost sm" @click="store.analysisInput = []">清空</button>
  </div>

  <div class="panel">
    <div class="tabs">
      <div v-for="t in tabs" :key="t.v" class="tab" :class="{ on: currentView === t.v }" @click="currentView = t.v">{{ t.label }}</div>
    </div>
    <div class="chart-card">
      <OverviewView v-if="currentView === 'overview'" :input-ids="inputIds" @save="save" />
      <VolcanoView v-else-if="currentView === 'volcano'" @save="save" />
      <DoseView v-else-if="currentView === 'dose'" @save="save" />
      <KmView v-else-if="currentView === 'km'" @save="save" />
      <PlateView v-else-if="currentView === 'plate'" @save="save" />
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import { store, toast } from '../store'
import OverviewView from './OverviewView.vue'
import VolcanoView from './VolcanoView.vue'
import DoseView from './DoseView.vue'
import KmView from './KmView.vue'
import PlateView from './PlateView.vue'

const tabs = [
  { v: 'overview', label: '数据总览' },
  { v: 'volcano', label: '差异表达火山图' },
  { v: 'dose', label: '剂量-反应 IC50' },
  { v: 'km', label: '生存分析 KM' },
  { v: 'plate', label: '孔板筛选' },
]
const currentView = ref('overview')
const inputIds = computed(() => store.analysisInput.map(s => s.id))
const router = useRouter()

async function loadDemo() {
  try {
    const data = await api.sequences({ seq_type: 'DNA', size: 5 })
    store.analysisInput = data.items
    currentView.value = 'overview'
    toast('已载入示例基因集（' + data.items.length + ' 条 DNA 序列）')
  } catch (e) { toast('载入示例集失败') }
}

async function save(type, payload) {
  if (!store.user) { toast('请先登录再保存分析方案'); router.push('/login'); return }
  try {
    await api.saveAnalysis({
      title: 'BioSeqViz 分析方案 · ' + tabs.find(t => t.v === type)?.label,
      analysis_type: type,
      input_sequence_ids: inputIds.value,
      params: payload?.thresholds || payload?.gene || {},
      result_payload: payload,
    })
    store.planCount++
    toast('分析方案已保存并关联到当前输入，可复现/分享')
  } catch (e) { toast(e.response?.data?.error || '保存失败') }
}
</script>

<template>
  <div>
    <div class="card-head">
      <div><h3>生存分析 · Kaplan-Meier 曲线 + Log-rank 检验</h3><p>按基因表达高低分组，含风险人数表与显著性 P 值</p></div>
      <button class="btn sm" @click="$emit('save', 'km', data)">保存分析方案</button>
    </div>
    <div class="controls">
      <label>分组基因 <select v-model="gene" @change="load"><option v-for="g in genes" :key="g" :value="g">{{ g }}</option></select></label>
    </div>
    <div class="svg-wrap">
      <svg viewBox="0 0 540 250" width="100%" style="max-width:540px">
        <g v-for="v in [0,25,50,75,100]" :key="v">
          <line x1="70" :y1="205 - v * 1.7" x2="500" :y2="205 - v * 1.7" stroke="#eef2f7"/>
          <text x="62" :y="209 - v * 1.7" text-anchor="end" font-size="10" fill="#94a3b8">{{ v }}%</text>
        </g>
        <line x1="70" y1="205" x2="500" y2="205" stroke="#cbd5e1"/>
        <text v-for="m in [0,6,12,18,24,30]" :key="m" :x="70 + m * 14" y="222" text-anchor="middle" font-size="10" fill="#94a3b8">{{ m }}</text>
        <path :d="stepPath(data.high_expression || [])" fill="none" stroke="#185fa5" stroke-width="2.5"/>
        <path :d="stepPath(data.low_expression || [])" fill="none" stroke="#d85a30" stroke-width="2.5"/>
        <text x="295" y="242" text-anchor="middle" font-size="11" fill="#64748b">随访时间 (月)</text>
        <text x="510" y="40" font-size="11" fill="#64748b">生存率</text>
      </svg>
    </div>
    <div class="legend"><span><i style="background:#185fa5"></i>高表达组</span><span><i style="background:#d85a30"></i>低表达组</span></div>
    <div class="insights">
      <div class="insight"><div class="v">P = {{ data.p_value }}</div><div class="k">Log-rank 检验 {{ data.significant ? '（显著）' : '（不显著）' }}</div></div>
      <div class="insight"><div class="v">{{ data.gene }}</div><div class="k">高/低表达分组依据</div></div>
      <div class="insight"><div class="v">n = {{ data.sample_size }}</div><div class="k">样本量 · 事件数 {{ data.events }}</div></div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api/client'

defineEmits(['save'])
const genes = ['BRCA1', 'TP53', 'EGFR']
const gene = ref('BRCA1')
const data = ref({ p_value: 0.003, significant: true, sample_size: 120, events: 46, high_expression: [], low_expression: [] })

function stepPath(pts) {
  if (!pts.length) return ''
  const X = m => 70 + m * 14
  const Y = v => 205 - v * 1.7
  let d = 'M' + X(pts[0][0]) + ',' + Y(pts[0][1])
  for (let i = 1; i < pts.length; i++) d += 'L' + X(pts[i][0]) + ',' + Y(pts[i - 1][1]) + 'L' + X(pts[i][0]) + ',' + Y(pts[i][1])
  return d
}
async function load() {
  try { data.value = await api.km(gene.value) } catch (e) { /* ignore */ }
}
onMounted(load)
</script>

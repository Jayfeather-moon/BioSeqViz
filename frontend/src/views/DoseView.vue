<template>
  <div>
    <div class="card-head">
      <div><h3>剂量-反应分析 · 四参数 Logistic 拟合</h3><p>自动求 IC50 与拟合优度 R²，支持多化合物曲线叠加对比</p></div>
      <button class="btn sm" @click="$emit('save', 'dose', { curves })">保存分析方案</button>
    </div>
    <div class="controls">
      <label v-for="c in allCompounds" :key="c.name">
        <input type="checkbox" :checked="selected.includes(c.name)" @change="toggle(c.name)">
        <i :style="{ display: 'inline-block', width: '9px', height: '9px', borderRadius: '2px', background: c.color }"></i>
        {{ c.name }}
      </label>
    </div>
    <div class="svg-wrap">
      <svg viewBox="0 0 540 250" width="100%" style="max-width:540px">
        <g v-for="v in [0,25,50,75,100]" :key="v">
          <line x1="70" :y1="205 - v * 1.7" x2="520" :y2="205 - v * 1.7" stroke="#eef2f7"/>
          <text x="62" :y="205 - v * 1.7 + 4" text-anchor="end" font-size="10" fill="#94a3b8">{{ v }}%</text>
        </g>
        <line x1="70" y1="205" x2="520" y2="205" stroke="#cbd5e1"/>
        <text v-for="v in [0.1,1,10,100]" :key="v" :x="70 + (Math.log10(v) + 1) * 46" y="222" text-anchor="middle" font-size="10" fill="#94a3b8">{{ v }}</text>
        <text x="295" y="242" text-anchor="middle" font-size="11" fill="#64748b">化合物浓度 (µM, 对数)</text>
        <g v-for="c in curves" :key="c.name">
          <path :d="pathOf(c)" fill="none" :stroke="c.color" stroke-width="2.5"/>
          <circle :cx="70 + (Math.log10(c.ic50) + 1) * 46" :cy="205 - 50 * 1.7" r="4" :fill="c.color"/>
          <text :x="70 + (Math.log10(c.ic50) + 1) * 46" :y="205 - 50 * 1.7 - 9" text-anchor="middle" font-size="10" :fill="c.color">IC50 {{ c.ic50 }}µM</text>
        </g>
      </svg>
    </div>
    <div class="legend"><span><i style="background:#185fa5"></i>抑制率 (%) · 四参数拟合</span><span>纵轴：细胞活力抑制率</span></div>
    <div class="insights">
      <div v-for="c in curves" :key="c.name" class="insight">
        <div class="v" :style="{ color: c.color }">{{ c.ic50 }} µM</div>
        <div class="k">{{ c.name }} · IC50 (R²={{ c.r2 }})</div>
      </div>
      <div v-if="!curves.length" class="insight"><div class="v">—</div><div class="k">请勾选化合物</div></div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api/client'

defineEmits(['save'])
const allCompounds = [
  { name: 'Compound A', color: '#185fa5' },
  { name: 'Compound B', color: '#d85a30' },
  { name: 'Compound C', color: '#0f6e56' },
]
const selected = ref(['Compound A', 'Compound B'])
const curves = ref([])

function pathOf(c) {
  return c.samples.map((s, i) => {
    const px = 70 + (Math.log10(s.concentration) + 1) * 46
    const py = 205 - s.inhibition * 1.7
    return (i ? 'L' : 'M') + px.toFixed(1) + ',' + py.toFixed(1)
  }).join('')
}
async function load() {
  try { curves.value = (await api.dose({ compounds: selected.value })).curves } catch (e) { /* ignore */ }
}
function toggle(name) {
  const i = selected.value.indexOf(name)
  if (i >= 0) selected.value.splice(i, 1)
  else selected.value.push(name)
  load()
}
onMounted(load)
</script>

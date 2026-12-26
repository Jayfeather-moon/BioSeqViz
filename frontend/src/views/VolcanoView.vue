<template>
  <div>
    <div class="card-head">
      <div><h3>差异表达分析 · 火山图</h3><p>FDR 校正 + 双阈值筛选，拖动阈值显著基因数实时重算</p></div>
      <button class="btn sm" @click="$emit('save', 'volcano', data)">保存分析方案</button>
    </div>
    <div class="controls">
      <label>|log2FC| ≥ <input type="range" v-model.number="fc" min="0.5" max="3.5" step="0.1" @input="load"><b>{{ fc }}</b></label>
      <label>-log10P ≥ <input type="range" v-model.number="p" min="0.5" max="5" step="0.1" @input="load"><b>{{ p }}</b></label>
    </div>
    <div class="svg-wrap">
      <svg viewBox="0 0 540 250" width="100%" style="max-width:540px">
        <line x1="40" y1="215" x2="510" y2="215" stroke="#cbd5e1"/>
        <line x1="270" y1="25" x2="270" y2="215" stroke="#cbd5e1" stroke-dasharray="3 3"/>
        <line :x1="270 + fc * 52" y1="25" :x2="270 + fc * 52" y2="215" stroke="#f0997b" stroke-dasharray="4 3"/>
        <line :x1="270 - fc * 52" y1="25" :x2="270 - fc * 52" y2="215" stroke="#85b7eb" stroke-dasharray="4 3"/>
        <line x1="40" :y1="215 - p * 30" x2="510" :y2="215 - p * 30" stroke="#e2e8f0" stroke-dasharray="4 3"/>
        <g v-for="g in data.points" :key="g.gene">
          <circle :cx="270 + g.log2fc * 52" :cy="215 - g.neg_log10_q * 30"
                  :r="g.significant ? 5 : 3.5"
                  :fill="g.direction === 'up' ? '#d85a30' : g.direction === 'down' ? '#185fa5' : '#cbd5e1'"
                  :opacity="g.significant ? 0.9 : 0.75">
            <title>{{ g.gene }} log2FC={{ g.log2fc }} -log10Q={{ g.neg_log10_q }}</title>
          </circle>
          <text v-if="g.significant && ['TP53','BRCA1','MYC','CDKN2A','RB1'].includes(g.gene)"
                :x="270 + g.log2fc * 52 + 7" :y="215 - g.neg_log10_q * 30 - 5" font-size="10" fill="#334155">{{ g.gene }}</text>
        </g>
        <text x="275" y="244" text-anchor="middle" font-size="11" fill="#64748b">log2 Fold Change</text>
        <text x="16" y="120" font-size="11" fill="#64748b" transform="rotate(-90 16 120)">-log10(校正 P)</text>
      </svg>
    </div>
    <div class="legend"><span><i style="background:#d85a30"></i>显著上调</span><span><i style="background:#185fa5"></i>显著下调</span><span><i style="background:#cbd5e1"></i>不显著</span></div>
    <div class="insights">
      <div class="insight"><div class="v">{{ data.up_count }}</div><div class="k">显著上调基因</div></div>
      <div class="insight"><div class="v">{{ data.down_count }}</div><div class="k">显著下调基因</div></div>
      <div class="insight"><div class="v">{{ data.fdr_method || 'BH' }} 校正</div><div class="k">多重检验校正方法</div></div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api/client'

defineEmits(['save'])
const fc = ref(1.0)
const p = ref(1.3)
const data = ref({ points: [], up_count: 0, down_count: 0, fdr_method: 'BH' })

async function load() {
  try { data.value = await api.volcano({ fc_cutoff: fc.value, p_cutoff: p.value }) } catch (e) { /* ignore */ }
}
onMounted(load)
</script>

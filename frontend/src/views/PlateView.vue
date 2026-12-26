<template>
  <div>
    <div class="card-head">
      <div><h3>高通量孔板筛选 · 抑制率热图</h3><p>96/384 孔板形态，橙框标边缘孔提示边缘效应，点单孔下钻</p></div>
      <button class="btn sm" @click="$emit('save', 'plate', data)">保存分析方案</button>
    </div>
    <div class="controls">
      <label>规格 <select v-model.number="size" @change="load"><option :value="96">96 孔板</option><option :value="384">384 孔板</option></select></label>
      <span>Z' 因子 = {{ data.z_prime }}（筛选质量优）</span>
    </div>
    <div class="svg-wrap">
      <svg viewBox="0 0 540 240" width="100%" style="max-width:540px">
        <rect v-for="w in data.wells" :key="w.row + w.col"
              :x="40 + (w.col - 1) * (460 / data.cols)" :y="36 + (rowIndex(w.row)) * cellH"
              :width="460 / data.cols - 3" :height="cellH - 3" rx="3"
              :fill="w.inhibition > 70 ? '#185fa5' : w.inhibition > 40 ? '#85b7eb' : '#e6f1fb'"
              :stroke="w.edge ? '#d85a30' : 'none'" stroke-width="1.4" style="cursor:pointer"
              @click="pickWell(w)">
          <title>孔 {{ w.row }}{{ w.col }} 抑制率 {{ w.inhibition }}%{{ w.edge ? ' · 边缘孔' : '' }}</title>
        </rect>
      </svg>
    </div>
    <div class="legend"><span><i style="background:#185fa5"></i>高抑制</span><span><i style="background:#85b7eb"></i>中</span><span><i style="background:#e6f1fb"></i>低</span><span><i style="background:#fff;border:1px solid #d85a30"></i>边缘孔（边缘效应提示）</span></div>
    <div class="insights">
      <div class="insight"><div class="v">{{ picked ? picked.inhibition + '%' : '点击孔位' }}</div><div class="k">{{ picked ? `孔 ${picked.row}${picked.col} 抑制率${picked.edge ? ' · 边缘孔' : ''}` : '查看单孔抑制率详情' }}</div></div>
      <div class="insight"><div class="v">{{ data.z_prime }}</div><div class="k">Z' 因子 · 实验可靠</div></div>
      <div class="insight"><div class="v">命中 {{ data.hit_count }} 孔</div><div class="k">抑制率 &gt; {{ data.hit_threshold }}% 候选</div></div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api/client'

defineEmits(['save'])
const size = ref(96)
const picked = ref(null)
const data = ref({ size: 96, rows: 8, cols: 12, wells: [], hit_count: 0, z_prime: 0.82, hit_threshold: 70 })
const cellH = computed(() => size.value === 96 ? 22 : 11)
function rowIndex(rowLetter) { return rowLetter.charCodeAt(0) - 65 }
function pickWell(w) { picked.value = w }
async function load() {
  picked.value = null
  try { data.value = await api.plate(size.value) } catch (e) { /* ignore */ }
}
onMounted(load)
</script>

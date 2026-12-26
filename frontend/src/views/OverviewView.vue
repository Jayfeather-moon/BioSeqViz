<template>
  <div>
    <div class="card-head">
      <div>
        <h3>数据总览 · 当前输入的质量与组成</h3>
        <p>{{ data.sequence_count ? ('基于送入的 ' + data.sequence_count + ' 条序列实时计算 · GC 含量分母不含 N') : '未送入序列时显示空态；请从左侧勾选并送入以联动刷新' }}</p>
      </div>
      <button class="btn sm" @click="$emit('save', 'overview', data)">保存分析方案</button>
    </div>
    <div class="kpis">
      <div class="kpi"><div class="v">{{ data.sequence_count || 5 }}</div><div class="k">序列 / 记录数</div></div>
      <div class="kpi"><div class="v">{{ data.total_length || '—' }}</div><div class="k">总长度 (bp/aa)</div></div>
      <div class="kpi"><div class="v">{{ data.avg_gc ? Number(data.avg_gc).toFixed(1) + '%' : '—' }}</div><div class="k">平均 GC 含量</div></div>
      <div class="kpi"><div class="v">{{ data.privacy_passed ? '通过' : '告警' }}</div><div class="k">隐私 / 质量扫描</div></div>
    </div>
    <div class="svg-wrap">
      <svg viewBox="0 0 540 250" width="100%" style="max-width:540px">
        <line x1="40" y1="210" x2="510" y2="210" stroke="#cbd5e1" stroke-width="1"/>
        <line x1="40" y1="40" x2="40" y2="210" stroke="#cbd5e1" stroke-width="1"/>
        <text v-for="v in [0,25,50,75,100]" :key="v" x="34" :y="210 - v * 1.7 + 4" text-anchor="end" font-size="10" fill="#94a3b8">{{ v }}%</text>
        <g v-for="(b, i) in bars" :key="b.accession">
          <rect :x="40 + i * (460 / Math.max(bars.length, 1)) + 8" :y="210 - b.gc_content * 1.7"
                :width="Math.min(46, 460 / Math.max(bars.length, 1) - 16)" :height="b.gc_content * 1.7" rx="4" fill="#185fa5"/>
          <text :x="40 + i * (460 / Math.max(bars.length, 1)) + 8 + Math.min(46, 460 / Math.max(bars.length, 1) - 16) / 2"
                :y="202 - b.gc_content * 1.7" text-anchor="middle" font-size="11" fill="#185fa5">{{ Number(b.gc_content).toFixed(1) }}%</text>
          <text :x="40 + i * (460 / Math.max(bars.length, 1)) + 8 + Math.min(46, 460 / Math.max(bars.length, 1) - 16) / 2"
                y="228" text-anchor="middle" font-size="11" fill="#64748b">{{ b.gene_name }}</text>
        </g>
        <text v-if="!bars.length" x="275" y="130" text-anchor="middle" font-size="12" fill="#94a3b8">载入序列后显示 GC 分布</text>
        <text x="275" y="246" text-anchor="middle" font-size="11" fill="#64748b">各序列 GC 含量（%）</text>
      </svg>
    </div>
    <div class="insights">
      <div class="insight"><div class="v">{{ data.privacy_passed ? '无敏感字段' : '检出敏感字段' }}</div><div class="k">隐私扫描：{{ data.privacy_passed ? '未检出患者 ID / 身份证' : Object.keys(data.privacy_findings || {}).join('、') }}</div></div>
      <div class="insight"><div class="v">{{ data.annotation_versions || 0 }} 个注释版本</div><div class="k">批注与来源可追溯、可复现</div></div>
      <div class="insight"><div class="v">联动就绪</div><div class="k">{{ data.batch_effect?.message || '收藏/标签集可直接进入下方专业分析' }}</div></div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { api } from '../api/client'

const props = defineProps({ inputIds: { type: Array, default: () => [] } })
defineEmits(['save'])
const data = ref({ sequence_count: 0, total_length: 0, avg_gc: 0, privacy_passed: true, privacy_findings: {}, annotation_versions: 0, gc_bars: [] })
const bars = computed(() => data.value.gc_bars || [])

async function load() {
  try { data.value = await api.overview(props.inputIds) } catch (e) { /* 保留空态 */ }
}
watch(() => props.inputIds, load, { deep: true })
onMounted(load)
</script>

<template>
  <div class="panel">
    <div class="card-head" style="padding:18px 20px 0">
      <div><h3>分析方案历史</h3><p>保存于 analysis_result 表，参数与输入序列可复现、可共享</p></div>
      <span class="sub">{{ items.length }} 条方案</span>
    </div>
    <div style="padding:14px 20px;overflow-y:auto">
      <div v-if="!items.length" style="padding:30px;text-align:center;color:var(--muted)">暂无分析方案，请在工作台点击「保存分析方案」</div>
      <div v-for="r in items" :key="r.id" class="seq-item" style="cursor:default">
        <div class="seq-top">
          <span class="seq-gene">{{ r.title }}</span>
          <span class="badge b-dna">{{ r.analysis_type }}</span>
          <button class="btn ghost sm" style="margin-left:auto" @click="restore(r)">载入输入序列</button>
        </div>
        <div class="seq-meta"><span>方案 #{{ r.id }}</span><span>输入 {{ (r.input_sequence_ids || []).length }} 条序列</span><span>{{ r.created_at }}</span></div>
        <div class="mono" style="margin-top:6px;padding-left:22px">参数：{{ JSON.stringify(r.params || {}) }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import { store, toast } from '../store'

const items = ref([])
const router = useRouter()

async function load() {
  try { items.value = (await api.analysisHistory()).items } catch (e) { toast('请先登录查看方案历史') }
}
async function restore(r) {
  const ids = r.input_sequence_ids || []
  if (!ids.length) { toast('该方案无关联输入序列'); return }
  try {
    const data = await api.sequences({ ids: ids.join(','), size: 100 })
    store.analysisInput = data.items
    toast('已恢复方案 #' + r.id + ' 的输入序列集')
    router.push('/')
  } catch (e) { toast('恢复失败') }
}
onMounted(load)
</script>

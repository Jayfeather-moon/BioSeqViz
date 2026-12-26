<template>
  <div class="panel">
    <div class="card-head" style="padding:18px 20px 0">
      <div><h3>我的收藏夹</h3><p>收藏序列集可一键送入分析工作台，体现「序列资产 → 科学结论」闭环</p></div>
      <button class="btn sm" :disabled="!items.length" @click="sendAll">全部送入分析</button>
    </div>
    <div style="padding:14px 20px;overflow-y:auto">
      <div v-if="!items.length" style="padding:30px;text-align:center;color:var(--muted)">暂无收藏，请在左侧序列资产库点击 ★ 收藏</div>
      <div v-for="s in items" :key="s.id" class="seq-item sel" style="cursor:default">
        <div class="seq-top">
          <span class="seq-gene">{{ s.gene_name }}</span>
          <span class="badge" :class="s.seq_type === 'DNA' ? 'b-dna' : s.seq_type === 'RNA' ? 'b-rna' : 'b-prot'">{{ s.seq_type === 'PROTEIN' ? '蛋白' : s.seq_type }}</span>
          <button class="btn ghost sm" style="margin-left:auto" @click="sendOne(s.id)">送入分析</button>
          <button class="btn ghost sm" @click="remove(s.id)">取消收藏</button>
        </div>
        <div class="seq-meta"><span>{{ s.accession }}</span><span>{{ s.organism }}</span><span>{{ s.length }} bp/aa</span><span>GC {{ s.seq_type === 'PROTEIN' ? '—' : Number(s.gc_content).toFixed(1) + '%' }}</span></div>
        <div style="font-size:11px;color:var(--muted);margin-top:5px;padding-left:22px">笔记：{{ s.note || '—' }}</div>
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
  try { items.value = (await api.myCollections()).items } catch (e) { toast('请先登录查看收藏') }
}
async function sendIds(ids) {
  try {
    const data = await api.sequences({ ids: ids.join(','), size: 100 })
    store.analysisInput = data.items
    toast('已将 ' + data.items.length + ' 条收藏序列送入分析工作台')
    router.push('/')
  } catch (e) { toast('送入失败') }
}
function sendOne(id) { sendIds([id]) }
function sendAll() { sendIds(items.value.map(s => s.id)) }
async function remove(id) {
  try { await api.removeCollection(id); toast('已取消收藏'); load() } catch (e) { toast('操作失败') }
}
onMounted(load)
</script>

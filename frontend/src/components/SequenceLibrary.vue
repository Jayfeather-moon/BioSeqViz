<template>
  <div class="panel">
    <div class="phead">
      <h2>序列资产库</h2>
      <div style="display:flex;align-items:center;gap:8px">
        <span class="sub" id="libCount">{{ total }} 条</span>
        <button class="btn sm ghost" title="导入 FASTA" @click="showImport = true">+ FASTA</button>
      </div>
    </div>
    <div class="lib-controls">
      <div class="search"><span style="color:#94a3b8">⌕</span><input v-model="keyword" placeholder="搜索基因名 / ID / 物种 / 标签…" @input="load"></div>
      <div class="chips">
        <span v-for="c in chips" :key="c.t" class="chip" :class="{ on: typeFilter === c.t }" @click="setType(c.t)">{{ c.label }}</span>
      </div>
    </div>
    <div class="lib-list">
      <div v-for="s in items" :key="s.id" class="seq-item" :class="{ sel: store.selected.has(s.id) }" @click="toggleSel(s.id)">
        <div class="seq-top">
          <input type="checkbox" :checked="store.selected.has(s.id)" @click.stop="toggleSel(s.id)">
          <span class="seq-gene">{{ s.gene_name }}</span>
          <span class="badge" :class="badgeClass(s.seq_type)">{{ typeLabel(s.seq_type) }}</span>
          <span class="star" :class="{ on: s.favorite }" @click.stop="toggleFav(s)">★</span>
        </div>
        <div class="seq-meta">
          <span>{{ s.accession }}</span>
          <span>{{ shortSpecies(s.organism) }}</span>
          <span>{{ s.seq_type === 'PROTEIN' ? s.length + ' aa' : s.length + ' bp' }}</span>
          <span>GC {{ s.seq_type === 'PROTEIN' ? '—' : Number(s.gc_content).toFixed(1) + '%' }}</span>
        </div>
        <div class="seq-tags">
          <span v-for="t in s.tags" :key="t.id" class="tag">{{ t.name }}</span>
          <span class="tag" style="color:var(--blue);cursor:pointer" @click.stop="toggleDetail(s.id)">详情/注释 {{ s.annotation_version }}</span>
        </div>
        <SequenceDetail v-if="detailId === s.id" :seq="s" @changed="load" />
      </div>
      <div v-if="!items.length && !loading" style="padding:24px;text-align:center;color:var(--muted);font-size:12px">无匹配序列</div>
    </div>
    <div class="lib-foot">
      <button class="btn full" id="sendBtn" :disabled="!store.selected.size" @click="sendToAnalysis">
        送入分析工作台（已选 <span id="selCount">{{ store.selected.size }}</span> 条）
      </button>
      <div style="font-size:10px;color:var(--muted);margin-top:7px;text-align:center">勾选序列作为分析输入 · 点条目查看注释与版本</div>
    </div>

    <FastaImportDialog v-model="showImport" @imported="load" />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import { store, toast } from '../store'
import SequenceDetail from './SequenceDetail.vue'
import FastaImportDialog from './FastaImportDialog.vue'

const keyword = ref('')
const typeFilter = ref('ALL')
const items = ref([])
const total = ref(0)
const loading = ref(false)
const detailId = ref(null)
const showImport = ref(false)
const router = useRouter()

const chips = [
  { t: 'ALL', label: '全部' }, { t: 'DNA', label: 'DNA' }, { t: 'RNA', label: 'RNA' },
  { t: 'PROTEIN', label: '蛋白' }, { t: 'FAV', label: '★ 收藏' },
]

function badgeClass(t) { return t === 'DNA' ? 'b-dna' : t === 'RNA' ? 'b-rna' : 'b-prot' }
function typeLabel(t) { return t === 'PROTEIN' ? '蛋白' : t }
function shortSpecies(s) { return s && s.includes(' ') ? s.split(' ')[1] : s }

async function load() {
  loading.value = true
  try {
    const params = { q: keyword.value, size: 100 }
    if (['DNA', 'RNA', 'PROTEIN'].includes(typeFilter.value)) params.seq_type = typeFilter.value
    if (typeFilter.value === 'FAV') params.favorite = 1
    const data = await api.sequences(params)
    items.value = data.items
    total.value = data.total
  } catch (e) {
    toast('加载序列失败：' + (e.response?.data?.error || '请检查后端服务'))
  } finally {
    loading.value = false
  }
}
function setType(t) { typeFilter.value = t; load() }
function toggleSel(id) {
  store.selected.has(id) ? store.selected.delete(id) : store.selected.add(id)
}
function toggleDetail(id) { detailId.value = detailId.value === id ? null : id }
async function toggleFav(s) {
  if (!store.user) { toast('请先登录再收藏序列'); router.push('/login'); return }
  try {
    if (s.favorite) { await api.removeCollection(s.id); s.favorite = 0 }
    else { await api.addCollection({ sequence_id: s.id }); s.favorite = 1 }
    toast(s.favorite ? '已加入我的收藏' : '已取消收藏')
    if (typeFilter.value === 'FAV') load()
  } catch (e) { toast(e.response?.data?.error || '操作失败') }
}
function sendToAnalysis() {
  store.analysisInput = items.value.filter(s => store.selected.has(s.id))
  toast('已将 ' + store.analysisInput.length + ' 条序列送入分析工作台')
  if (router.currentRoute.value.path !== '/') router.push('/')
}
onMounted(load)
</script>

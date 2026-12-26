<template>
  <div class="detail-box" @click.stop>
    <h4>{{ seq.gene_name }} · {{ seq.accession }} 注释版本</h4>
    <div class="mono">{{ seq.sequence ? seq.sequence.slice(0, 120) : '' }}{{ seq.sequence && seq.sequence.length > 120 ? '…' : '' }}</div>
    <div style="font-size:11px;color:var(--muted);margin:8px 0">
      碱基组成 {{ seq.seq_type === 'PROTEIN' ? '（蛋白序列不适用 GC）' : 'A ' + seq.a_count + ' · T/U ' + seq.t_count + ' · G ' + seq.g_count + ' · C ' + seq.c_count }}
    </div>
    <div v-for="a in annotations" :key="a.version" class="anno">
      <b>v{{ a.version }}</b> · {{ a.go_term }} · {{ a.description }}
      <span style="color:var(--muted)">({{ a.reference_pubmed || '—' }})</span>
    </div>
    <div v-if="showAdd" style="margin-top:10px;border-top:1px solid var(--line);padding-top:8px">
      <input v-model="form.go_term" placeholder="GO 术语" style="width:100%;margin-bottom:5px;padding:5px;border:1px solid var(--line);border-radius:5px;font-size:11px">
      <input v-model="form.description" placeholder="功能描述" style="width:100%;margin-bottom:5px;padding:5px;border:1px solid var(--line);border-radius:5px;font-size:11px">
      <input v-model="form.reference_pubmed" placeholder="文献编号" style="width:100%;margin-bottom:5px;padding:5px;border:1px solid var(--line);border-radius:5px;font-size:11px">
      <button class="btn sm" @click="submitAnnotation">提交新版本</button>
      <button class="btn ghost sm" style="margin-left:6px" @click="showAdd = false">取消</button>
    </div>
    <button v-else class="btn ghost sm" style="margin-top:8px" @click="requireLogin">+ 新增注释版本</button>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api/client'
import { store, toast } from '../store'

const props = defineProps({ seq: { type: Object, required: true } })
const emit = defineEmits(['changed'])
const annotations = ref([])
const showAdd = ref(false)
const form = reactive({ go_term: '', description: '', pathway: '', reference_pubmed: '' })
const router = useRouter()

async function loadAnnotations() {
  try { annotations.value = (await api.annotations(props.seq.id)).items } catch (e) { toast('注释加载失败') }
}
function requireLogin() {
  if (!store.user) { toast('请先登录再新增注释版本'); router.push('/login'); return }
  showAdd.value = true
}
async function submitAnnotation() {
  try {
    await api.addAnnotation(props.seq.id, { ...form })
    form.go_term = form.description = form.pathway = form.reference_pubmed = ''
    showAdd.value = false
    await loadAnnotations()
    emit('changed')
    toast('已生成新注释版本，历史记录完整保留')
  } catch (e) { toast(e.response?.data?.error || '提交失败') }
}
onMounted(loadAnnotations)
</script>

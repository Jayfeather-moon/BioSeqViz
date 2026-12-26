<template>
  <el-dialog v-model="visible" title="FASTA 录入与自动解析" width="520px" :append-to-body="true">
    <p style="font-size:11px;color:var(--muted);margin-bottom:10px">
      支持粘贴或上传多段 FASTA，自动识别 DNA / RNA / 蛋白、校验非法字符并计算长度与 GC 含量。
    </p>
    <el-input v-model="fastaText" type="textarea" :rows="8" placeholder=">SIM_NEW_001 gene=MYGENE organism=[Homo sapiens]&#10;ATGCGTAGCTAGCTAGCATCG" />
    <div style="display:flex;gap:8px;align-items:center;margin-top:10px">
      <input type="file" accept=".fa,.fasta,.txt" @change="onFile">
      <button class="btn ghost sm" style="margin-left:auto" @click="fillExample">填入示例</button>
    </div>
    <div v-if="result" style="margin-top:12px;padding:10px;background:var(--bg);border-radius:8px;font-size:11px">
      <div>解析 {{ result.total_parsed }} 条 · 成功导入 {{ result.imported.length }} 条 · 跳过 {{ result.skipped.length }} 条 · 错误 {{ result.errors.length }} 条</div>
      <div v-for="e in result.errors" :key="e.accession" style="color:var(--coral)">{{ e.accession }}: {{ e.reason }}</div>
    </div>
    <template #footer>
      <button class="btn ghost sm" @click="visible = false">取消</button>
      <button class="btn sm" style="margin-left:8px" :disabled="!fastaText.trim() || loading" @click="submit">
        {{ loading ? '解析中…' : '解析并入库' }}
      </button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { api } from '../api/client'
import { store, toast } from '../store'

const props = defineProps({ modelValue: Boolean })
const emit = defineEmits(['update:modelValue', 'imported'])
const visible = ref(props.modelValue)
const fastaText = ref('')
const loading = ref(false)
const result = ref(null)

watch(() => props.modelValue, v => { visible.value = v })
watch(visible, v => { emit('update:modelValue', v) })

function onFile(e) {
  const file = e.target.files?.[0]
  if (file) file.text().then(t => { fastaText.value = t })
}
function fillExample() {
  fastaText.value = '>SIM_NEW_001 gene=DEMO1 organism=[Homo sapiens]\nATGCGTAGCTAGCTAGCATCGATCGATCGATCGATCGATCG\n>SIM_NEW_002 gene=DEMO2 organism=[Homo sapiens]\nAUGGCUAGCUAGCUAGCUAUGCUAGCUAGCUAGCUAUGC'
}
async function submit() {
  if (!store.user) { toast('请先登录再导入 FASTA'); visible.value = false; return }
  loading.value = true
  try {
    result.value = await api.importFasta(fastaText.value)
    if (result.value.imported.length) {
      toast('成功导入 ' + result.value.imported.length + ' 条序列')
      emit('imported')
    } else {
      toast('未导入新序列，请查看解析结果')
    }
  } catch (e) { toast(e.response?.data?.error || '导入失败') }
  finally { loading.value = false }
}
</script>

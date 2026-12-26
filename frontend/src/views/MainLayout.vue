<template>
  <div class="layout">
    <SequenceLibrary />
    <div class="work">
      <router-view />
      <div class="footer-note">BioSeqViz · 序列资产库（FASTA 解析 / 注释版本 / 标签收藏 / 多维检索）与 BioViz 专业分析引擎联动 · 灰底为课程部署与证据层，不在界面体现</div>
    </div>
  </div>
</template>

<script setup>
import SequenceLibrary from '../components/SequenceLibrary.vue'
</script>

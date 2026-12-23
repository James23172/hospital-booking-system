<template>
  <main class="feedback-page"><h2>意见反馈</h2><el-alert title="本地演示：反馈仅保存在当前账号的本机浏览器中，不会发送给医院或客服。" type="info" :closable="false" />
    <el-input v-model="content" type="textarea" :rows="5" maxlength="1000" show-word-limit placeholder="描述你遇到的问题或建议" style="margin:24px 0" />
    <el-button type="primary" :disabled="loading" @click="save">保存反馈到本机</el-button>
    <section class="feedback-history"><h3>本机反馈记录</h3><p v-if="!history.length">暂无反馈记录</p>
      <article v-for="item in history" :key="item.id"><small>{{ item.createdAt }}</small><p>{{ item.content }}</p><el-button size="mini" @click="remove(item.id)">删除此记录</el-button></article>
    </section>
  </main>
</template>
<script>
import { demoAccountKey } from '@/utils/demoIdentity'
export default {
  data: () => ({ content: '', history: [], storageKey: null, loading: true }),
  async mounted() {
    try {
      const account = await demoAccountKey()
      if (account) {
        this.storageKey = 'yygh:feedback:' + account
        try { this.history = JSON.parse(localStorage.getItem(this.storageKey)) || [] } catch (_) { this.history = [] }
      }
    } catch (_) {} finally { this.loading = false }
  },
  methods: {
    save() { if (!this.storageKey) return this.$message.error('请先登录后保存反馈'); if (!this.content.trim()) return this.$message.error('请填写反馈内容');
      const rows = [{ id: Date.now().toString(36) + Math.random().toString(36).slice(2), content: this.content.trim(), createdAt: new Date().toLocaleString('zh-CN') }, ...this.history].slice(0, 20)
      try { localStorage.setItem(this.storageKey, JSON.stringify(rows)); this.history = rows; this.content = ''; this.$message.success('反馈已保存到本机') } catch (_) { this.$message.error('浏览器存储不可用，未能保存') }
    },
    remove(id) { const rows = this.history.filter(item => item.id !== id); try { localStorage.setItem(this.storageKey, JSON.stringify(rows)); this.history = rows } catch (_) { this.$message.error('未能删除，请重试') } }
  }
}
</script>
<style scoped>.feedback-page { max-width:1000px; margin:30px auto; padding:28px; } h2,h3 { color:#315a7f; margin-bottom:20px; } .feedback-history { margin-top:36px; } article { padding:20px; border:1px solid #e1edf7; border-radius:8px; margin:14px 0; } article p { margin:14px 0; white-space:pre-wrap; } small { color:#8397aa; }</style>

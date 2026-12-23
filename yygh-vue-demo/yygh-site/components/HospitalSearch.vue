<template>
  <div class="hospital-search-widget" :class="{ 'below-navigation': belowNavigation }" @focusout="onFocusOut">
    <el-input v-model="keyword" placeholder="输入医院名称，支持子串匹配" clearable @focus="open = true" @input="queueSearch" @keyup.enter.native="search">
      <el-button slot="append" icon="el-icon-search" @click="search">搜索</el-button>
    </el-input>
    <div v-if="open && keyword.trim()" class="hospital-search-results" aria-live="polite">
      <div v-if="loading" class="search-state">正在查找医院…</div>
      <div v-else-if="failed" class="search-state">查询失败，请点击搜索重试</div>
      <template v-else>
        <a v-for="hospital in hospitals" :key="hospital.hoscode" :href="'/hospital/' + hospital.hoscode" class="hospital-search-result">
          <strong>{{ hospital.hosname }}</strong><small>{{ hospital.address || '查看医院介绍与科室' }}</small>
        </a>
        <div v-if="!hospitals.length" class="search-state">没有匹配的医院，试试“演示”或“协和”</div>
      </template>
    </div>
  </div>
</template>
<script>
import hospitalApi from '@/api/hosp'
export default {
  props: { belowNavigation: Boolean },
  data: () => ({ keyword: '', hospitals: [], loading: false, failed: false, timer: null, sequence: 0, open: false }),
  beforeDestroy() { clearTimeout(this.timer); this.sequence++ },
  methods: {
    onFocusOut(event) { if (!this.$el.contains(event.relatedTarget)) this.open = false },
    queueSearch() {
      this.open = true
      clearTimeout(this.timer)
      this.sequence++
      this.hospitals = []
      this.failed = false
      if (!this.keyword.trim()) { this.loading = false; this.$emit('results', null, ''); return }
      this.loading = true
      this.timer = setTimeout(this.search, 250)
    },
    async search() {
      this.open = true
      clearTimeout(this.timer)
      const term = this.keyword.trim()
      const sequence = ++this.sequence
      if (!term) { this.loading = false; this.hospitals = []; this.$emit('results', null, ''); return }
      this.loading = true; this.failed = false
      try {
        const response = await hospitalApi.getPageList(1, 50, { hosname: term })
        if (sequence !== this.sequence) return
        this.hospitals = response.data.content
        this.$emit('results', this.hospitals, term)
      } catch (_) { if (sequence === this.sequence) this.failed = true }
      finally { if (sequence === this.sequence) this.loading = false }
    }
  }
}
</script>
<style scoped>
.hospital-search-widget { position:relative; width:100%; min-width:250px; }
.below-navigation .hospital-search-results { top:calc(100% + 70px); }
.hospital-search-results { position:absolute; top:44px; left:0; right:0; z-index:1100; background:#fff; box-shadow:0 5px 20px #21496b22; border:1px solid #e0ebf7; border-radius:6px; max-height:300px; overflow:auto; }
.hospital-search-result { display:block; padding:14px 16px; border-bottom:1px solid #eff3f8; }
.hospital-search-result:hover { background:#f1f8ff; }
.hospital-search-result strong { display:block; color:#305a82; font-size:14px; }
.hospital-search-result small { display:block; margin-top:6px; color:#8497a9; font-size:12px; }
.search-state { padding:16px; color:#7d8e9f; font-size:13px; }
</style>

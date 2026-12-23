<template><main class="closures-page"><a :href="'/hospital/' + $route.params.hoscode">← 返回医院</a><h2>{{ hospitalName }}停诊信息</h2>
  <p v-if="loading">正在查询已发布排班…</p><el-alert v-else-if="failed" title="停诊信息读取失败，请刷新重试" type="error" :closable="false" />
  <p v-else-if="!rows.length">当前已发布的排班中暂无停诊记录。预约请以具体日期的剩余号源为准。</p>
  <el-table v-else :data="rows"><el-table-column prop="workDate" label="日期" /><el-table-column prop="docname" label="医生" /><el-table-column prop="title" label="职称" /><el-table-column label="状态"><template>停诊</template></el-table-column></el-table>
  <p style="margin-top:24px"><a href="/order">查询或取消我的预约 →</a></p>
</main></template>
<script>
import request from '@/utils/request'
import hospitalApi from '@/api/hosp'
export default {
  data: () => ({ hospitalName: '', rows: [], loading: true, failed: false }),
  async mounted() {
    try {
      const hoscode = this.$route.params.hoscode
      const [hospital, schedules] = await Promise.all([hospitalApi.show(hoscode), request({ url: '/api/hosp/hospital/closedSchedules/' + encodeURIComponent(hoscode), method: 'get' })])
      this.hospitalName = hospital.data.hospital.hosname
      this.rows = schedules.data
    } catch (_) { this.failed = true } finally { this.loading = false }
  }
}
</script>
<style scoped>.closures-page { max-width:1000px; margin:30px auto; padding:28px; } h2 { color:#315a7f; margin:24px 0; } p { line-height:1.8; color:#71889c; } a { color:#2689df; }</style>

<template>
  <main class="utility-page"><h2>账号信息</h2><p>手机号和认证资料用于当前账号；昵称可单独修改。</p>
    <el-form v-if="user" label-width="130px" style="max-width:560px" @submit.native.prevent>
      <el-form-item label="登录手机号">{{ user.phone }}</el-form-item>
      <el-form-item label="昵称"><el-input v-model="nickname" placeholder="请输入昵称" maxlength="30" show-word-limit /></el-form-item>
      <el-form-item label="认证姓名">{{ user.name || '尚未填写' }}</el-form-item>
      <el-form-item label="认证状态">{{ statusText }}</el-form-item>
      <el-form-item><el-button type="primary" :loading="saving" @click="save">保存昵称</el-button><a href="/user" style="margin-left:18px">查看认证资料 →</a></el-form-item>
    </el-form>
  </main>
</template>
<script>
import userApi from '@/api/userInfo'
export default {
  data: () => ({ user: null, nickname: '', saving: false }),
  computed: { statusText() { return { 0: '未认证', 1: '待审核', 2: '已通过', '-1': '未通过' }[this.user.authStatus] || '未认证' } },
  mounted() { userApi.getUserInfo().then(r => { this.user = r.data; this.nickname = r.data.nickName || '' }) },
  methods: { async save() {
    if (!this.nickname.trim()) return this.$message.error('请输入昵称')
    this.saving = true
    try { const result = await userApi.updateBasic({ nickName: this.nickname.trim() }); this.user = result.data; this.$message.success('昵称已保存') } catch (_) {} finally { this.saving = false }
  } }
}
</script>
<style scoped>.utility-page { max-width:1000px; margin:30px auto; padding:28px; background:#fff; } h2 { margin-bottom:20px; color:#315a7f; } p { margin-bottom:28px; color:#8294a5; }</style>

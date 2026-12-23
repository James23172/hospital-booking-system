<template>
  <div class="nav-container page-component"><div class="page-container" style="margin:28px auto;max-width:900px;width:100%">
    <h2>实名认证</h2>
    <el-alert v-if="localDemo" title="本地模拟实名认证：请使用测试信息，无需真实身份证或上传照片，不代表完成真实身份核验。" type="info" :closable="false" />
    <p class="auth-status">当前状态：{{ statusText }}</p>
    <div v-if="localDemo" style="margin:20px 0"><el-button type="primary" plain :loading="generating" :disabled="loading" @click="generateIdentity">生成相同测试信息</el-button><span style="margin-left:14px;color:#8495a6">与当前账号在“添加就诊人”中生成的信息保持一致</span></div>
    <el-form v-if="localDemo || userInfo.authStatus === 0" ref="authForm" :model="userAuth" :rules="rules" label-width="120px" style="max-width:600px;margin-top:26px">
      <el-form-item label="姓名：" prop="name"><el-input v-model="userAuth.name" placeholder="请输入联系人姓名全称" maxlength="20" /></el-form-item>
      <el-form-item label="证件类型：" prop="certificatesType"><el-select v-model="userAuth.certificatesType" placeholder="请选择证件类型"><el-option v-for="item in certificatesTypeList" :key="item.value" :label="item.name" :value="item.value" /></el-select></el-form-item>
      <el-form-item label="证件号码：" prop="certificatesNo"><el-input v-model="userAuth.certificatesNo" placeholder="请输入联系人证件号码" maxlength="30" /></el-form-item>
      <el-form-item v-if="!localDemo" label="上传证件：" prop="certificatesUrl"><el-upload :action="fileUrl" :show-file-list="false" :on-success="onUploadSuccess"><el-button>上传证件照片</el-button><span v-if="userAuth.certificatesUrl">已上传</span></el-upload></el-form-item>
      <el-form-item><el-button type="primary" :loading="saving" @click="saveUserAuth">提交</el-button><a href="/patient/add" style="margin-left:18px">去添加就诊人 →</a></el-form-item>
    </el-form>
    <el-descriptions v-else :column="1" border><el-descriptions-item label="姓名">{{ userInfo.name }}</el-descriptions-item><el-descriptions-item label="证件号码">{{ userInfo.certificatesNo }}</el-descriptions-item></el-descriptions>
    <p v-if="localDemo" style="color:#8495a6;line-height:1.8">提交后保留为模拟待审核资料。演示医院可直接体验挂号；本地生成的信息按当前账号保存在此浏览器，切换账号不会混用。</p>
  </div></div>
</template>
<script>
import dictApi from '@/api/dict'
import userInfoApi from '@/api/userInfo'
import { demoIdentity } from '@/utils/demoIdentity'
export default {
  data: () => ({ localDemo: process.env.localDemo, saving: false, loading: true, generating: false, userInfo: { authStatus: 0 },
    userAuth: { name: '', certificatesType: '', certificatesNo: '', certificatesUrl: '' }, certificatesTypeList: [],
    fileUrl: 'http://localhost/api/oss/file/fileUpload?fileHost=userAuth',
    rules: { name: [{ required: true, message: '请输入姓名', trigger: 'blur' }], certificatesType: [{ required: true, message: '请选择证件类型' }], certificatesNo: [{ required: true, message: '请输入证件号码', trigger: 'blur' }], certificatesUrl: [{ required: true, message: '请上传证件照片' }] }
  }),
  computed: { statusText() { return this.localDemo && this.userInfo.authStatus === 1 ? '模拟资料已提交（待审核）' : ({ 0: '未认证', 1: '待审核', 2: '已通过', '-1': '审核未通过' }[this.userInfo.authStatus] || '未认证') } },
  mounted() { this.getUserInfo(); dictApi.findByDictCode('CertificatesType').then(r => { this.certificatesTypeList = r.data }) },
  methods: {
    getUserInfo() { return userInfoApi.getUserInfo().then(r => { this.userInfo = r.data; this.userAuth = { name: r.data.name || '', certificatesType: r.data.certificatesType || '', certificatesNo: r.data.certificatesNo || '', certificatesUrl: r.data.certificatesUrl || '' } }).catch(() => {}).finally(() => { this.loading = false }) },
    async generateIdentity() {
      if (this.loading || this.generating) return
      this.generating = true
      try {
        const identity = await demoIdentity()
        this.userAuth = { name: identity.name, certificatesType: identity.certificatesType, certificatesNo: identity.certificatesNo, certificatesUrl: 'demo://identity' }
        await this.$nextTick()
        this.$refs.authForm.clearValidate()
        this.$message.success('共享测试信息已填入')
      } catch (e) { this.$message.error(e.message) } finally { this.generating = false }
    },
    async saveUserAuth() {
      if (this.saving || !await this.$refs.authForm.validate().catch(() => false)) return
      this.saving = true
      try { await userInfoApi.saveUserAuth(this.userAuth); await this.getUserInfo(); this.$message.success(this.localDemo ? '模拟资料已提交' : '提交成功') } catch (_) { /* Shared handler displays request failures. */ } finally { this.saving = false }
    },
    onUploadSuccess(response) { if (response.code === 200) this.userAuth.certificatesUrl = response.data; else this.$message.error('上传失败') }
  }
}
</script>
<style scoped>.auth-status { padding:20px; margin-top:20px; background:#f1f7fe; color:#4475a2; }</style>

<template>
  <nav class="top-navigation" aria-label="常用导航">
    <a v-for="link in links" :key="link.path" :href="link.path" :class="{ active: $route.path === link.path }">{{ link.label }}</a>
  </nav>
</template>
<script>
export default {
  data: () => ({ links: [
    { path: '/', label: '首页' }, { path: '/hospital/DEMO_LOCAL', label: '医院与科室' },
    { path: '/user', label: '实名认证' }, { path: '/patient', label: '就诊人管理' },
    { path: '/order', label: '挂号订单' }, { path: '/account', label: '账号信息' },
    { path: '/feedback', label: '意见反馈' }, { path: '/help', label: '帮助中心' }
  ] })
}
</script>
<style scoped>
.top-navigation { display:flex; gap:8px; flex-wrap:wrap; max-width:1200px; margin:0 auto; padding:10px 0; border-bottom:1px solid #e9eef5; }
.top-navigation a { padding:9px 16px; color:#496783; border-radius:6px; font-size:14px; text-decoration:none; }
.top-navigation a:hover,.top-navigation a.active { background:#edf6ff; color:#2585de; }
</style>

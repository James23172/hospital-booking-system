<template>
  <div class="app-container">
    <div id="main">
      <div v-if="localDemo" style="background:#fff7df;color:#72541b;padding:10px;text-align:center;font-size:14px">
        本地演示：医院、医生与号源均为模拟数据，不发送真实短信，不接入真实支付。
      </div>
      <!-- 公共头 -->
      <myheader />
      <TopNavigation />
      <div class="main-container">
        <el-scrollbar class='page-component__scroll'>
          <!-- 内容区域 -->
          <nuxt />
        </el-scrollbar>
      </div>
      <!-- 公共底 -->
      <myfooter />
    </div>
  </div>
</template>
<script>
import '~/assets/css/app.css'
import '~/assets/css/chunk.css'
import '~/assets/css/iconfont.css'
import '~/assets/css/main.css'

import TopNavigation from '@/components/TopNavigation.vue'
import myheader from './myheader'
import myfooter from './myfooter'

export default {

  data() { return { localDemo: process.env.localDemo } },

  components: {
    myheader, myfooter, TopNavigation
  },

  mounted() {
    window.document.getElementById("__nuxt").classList.add("app-container")
    window.document.getElementById("__layout").classList.add("app-container")
  }
}
</script>
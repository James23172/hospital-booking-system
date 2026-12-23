<template>
  <div class="home page-component">
    <el-carousel indicator-position="outside">
      <el-carousel-item v-for="item in 2" :key="item">
        <img src="~assets/images/web-banner1.png" alt="">
      </el-carousel-item>
    </el-carousel>

    <!-- 搜索 -->
    <!-- 搜索 -->
    <div class="search-container"><div class="search-wrapper"><HospitalSearch @results="onHospitalSearch" /></div></div>

    <section v-if="localDemo" class="demo-directory">
      <div class="demo-directory-heading">
        <div><span class="demo-eyebrow">本地演示医院 · 综合门诊</span><h2>从了解科室，到完成一次模拟预约</h2>
          <p>6 个科室 · 12 位虚构医生 · 未来 7 天上午、下午排班。费用仅展示，预约无需支付。</p></div>
        <a href="/hospital/DEMO_LOCAL" class="demo-primary-link">查看医院与科室 →</a>
      </div>
      <div class="demo-department-grid">
        <a v-for="department in demoDepartments" :key="department.code" href="/hospital/DEMO_LOCAL" class="demo-department-card">
          <strong>{{ department.name }}</strong><span>{{ department.intro }}</span><small>{{ department.location }} · 2 位医生</small>
        </a>
      </div>
      <div class="demo-doctors-heading"><h3>认识演示医生</h3><span>按科室、医生职称和时段选择号源</span></div>
      <div class="demo-doctor-grid">
        <a v-for="doctor in demoDoctors" :key="doctor.name" href="/hospital/DEMO_LOCAL" class="demo-doctor-card">
          <div class="demo-doctor-avatar">{{ doctor.name.slice(0, 1) }}</div>
          <div><strong>{{ doctor.name }}</strong><small>{{ doctor.department }} · {{ doctor.title }}</small><p>{{ doctor.skill }}</p><span>展示费用 ¥{{ doctor.amount }}</span></div>
        </a>
      </div>
      <div class="demo-steps">演示指南：登录 → 一键生成测试就诊人 → 选择科室与日期 → 确认挂号 → 查看订单或取消退号</div>
    </section>

    <!-- bottom -->
    <div class="bottom">
      <div class="left">
        <div class="home-filter-wrapper">
          <div class="title"> 医院</div>
          <div>
            <div class="filter-wrapper">
              <span class="label">等级：</span>
              <div class="condition-wrapper">
                <span class="item v-link clickable" :class="hostypeActiveIndex == index ? 'selected' : ''"
                  v-for="(item, index) in hostypeList" :key="item.id" @click="hostypeSelect(item.value, index)">{{
                    item.name }}</span>
              </div>
            </div>
            <div class="filter-wrapper">
              <span class="label">地区：</span>
              <div class="condition-wrapper">
                <span class="item v-link clickable" :class="provinceActiveIndex == index ? 'selected' : ''"
                  v-for="(item, index) in districtList" :key="item.id" @click="districtSelect(item.value, index)">{{
                    item.name }}</span>
              </div>
            </div>
          </div>
        </div>
        <div class="v-scroll-list hospital-list">
          <div v-if="!list.length" style="padding:32px;color:#8495a6">暂无匹配医院，请更换关键词</div>
          <div class="v-card clickable list-item" v-for="item in list" :key="item.id">
            <div class="">
              <div class="hospital-list-item hos-item" index="0" @click="show(item.hoscode)">
                <div class="wrapper">
                  <div class="hospital-title"> {{ item.hosname }}</div>
                  <div class="bottom-container">
                    <div class="icon-wrapper">
                      <span class="iconfont"></span>{{ item.param.hostypeString }}
                    </div>
                    <div class="icon-wrapper">
                      <span class="iconfont"></span>每天{{ item.bookingRule.releaseTime }}放号
                    </div>
                  </div>
                </div>
                <img :src="'data:image/jpeg;base64,' + item.logoData" :alt="item.hosname" class="hospital-img">
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="right">
        <div class="common-dept">
          <div class="header-wrapper">
            <div class="title"> 常见科室</div>
            <div class="all-wrapper"><span>全部</span>
              <span class="iconfont icon"></span>
            </div>
          </div>
          <div class="content-wrapper">
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">神经内科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">消化内科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">呼吸内科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">内科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">神经外科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">妇科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark"> 产科 </a>
            <a href="/hospital/DEMO_LOCAL" class="item v-link clickable dark">儿科 </a>
          </div>
        </div>
        <div class="space">
          <div class="header-wrapper">
            <div class="title-wrapper">
              <div class="icon-wrapper"><span class="iconfont title-icon"></span>
              </div>
              <span class="title">平台公告</span>
            </div>
            <div class="all-wrapper">
              <span>全部</span>
              <span class="iconfont icon"></span>
            </div>
          </div>
          <div class="content-wrapper">
            <div class="notice-wrapper">
              <div class="point"></div>
              <a href="/help" class="notice v-link clickable dark">演示医院号源随启动更新，保留已有预约库存 </a>
            </div>
            <div class="notice-wrapper">
              <div class="point"></div>
              <a href="/help" class="notice v-link clickable dark">测试信息可在实名认证与就诊人页面共用 </a>
            </div>
            <div class="notice-wrapper">
              <div class="point"></div>
              <a href="/help" class="notice v-link clickable dark"> 演示预约无需支付，可在订单中取消 </a>
            </div>
          </div>
        </div>
        <div class="suspend-notice-list space">
          <div class="header-wrapper">
            <div class="title-wrapper">
              <div class="icon-wrapper">
                <span class="iconfont title-icon"></span>
              </div>
              <span class="title">停诊公告</span>
            </div>
            <div class="all-wrapper">
              <span>全部</span>
              <span class="iconfont icon"></span>
            </div>
          </div>
          <div class="content-wrapper">
            <div class="notice-wrapper">
              <div class="point"></div>
              <a href="/help" class="notice v-link clickable dark"> 查看当前演示医院的停诊信息 </a>
            </div>
            <div class="notice-wrapper">
              <div class="point"></div>
              <a href="/help" class="notice v-link clickable dark"> 取消预约后号源将自动退回 </a>
            </div>
            <div class="notice-wrapper">
              <div class="point"></div>
              <a href="/help" class="notice v-link clickable dark">预约前请确认科室、日期和就诊人 </a>
            </div>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import HospitalSearch from '@/components/HospitalSearch.vue'
import hospitalApi from '@/api/hosp'
import dictApi from '@/api/dict'
import demoDepartments from '@/assets/data/demo-catalog.json'
export default {
  components: { HospitalSearch },
  // asyncData：渲染组件之前异步获取数据
  asyncData({ params, error }) {
    return hospitalApi.getPageList(1, 10, null).then(response => {
      console.log(response.data);
      return {
        list: response.data.content,
        pages: response.data.totalPages
      }
    });
  },
  data() {
    return {
      localDemo: process.env.localDemo,
      demoDepartments,
      demoDoctors: demoDepartments.map(department => ({ ...department.doctors[0], department: department.name })),
      searchObj: {},
      searchVersion: 0,
      page: 1,
      limit: 10,

      hosname: '',
      hostypeList: [],
      districtList: [],

      hostypeActiveIndex: 0,
      provinceActiveIndex: 0
    }
  },

  created() {
    this.init()
  },

  mounted() {

  },

  methods: {
    async onHospitalSearch(results, term) {
      const version = ++this.searchVersion
      this.searchObj = { hosname: term }
      this.hostypeActiveIndex = 0
      this.provinceActiveIndex = 0
      this.page = 1
      this.list = results || []
      this.pages = 1
      if (results === null) {
        const response = await hospitalApi.getPageList(1, this.limit, this.searchObj)
        if (version === this.searchVersion) { this.list = response.data.content; this.pages = response.data.totalPages }
      }
    },
    init() {
      dictApi.findByDictCode("Hostype").then(response => {
        this.hostypeList = []
        this.hostypeList.push({ "name": "全部", "value": "" })
        for (let i in response.data) {
          this.hostypeList.push(response.data[i]);
        }
      })
      dictApi.findByDictCode('Beijin').then(response => {
        this.districtList = []
        this.districtList.push({ "name": "全部", "value": "" })
        for (let i in response.data) {
          this.districtList.push(response.data[i]);
        }
      })
    },

    // 查询医院列表
    getList() {
      hospitalApi.getPageList(this.page, this.limit, this.searchObj).then(response => {
        for(let i in response.data.content){
          this.list.push(response.data.content[i]);
        }
        this.pages = response.data.totalPages
      })
    },

    // 根据医院等级查询
    hostypeSelect(hostype, index) {
      this.list = []
      this.page = 1
      this.hostypeActiveIndex = index
      this.searchObj.hostype = hostype
      // 调用医院查询列表
      this.getList();
    },

    // 根据地区查询医院
    districtSelect(districtCode, index) {
      this.list = []
      this.page = 1
      this.provinceActiveIndex = index
      this.searchObj.districtCode = districtCode
      this.getList();
    },

    // 在输入框输入值，弹框下拉框，显示相关内容
    querySearchAsync(queryString, cb) {
      this.searchObj = []
      if(queryString == '') return
      hospitalApi.getByHosname(queryString).then(response => {
        for (let i = 0, len = response.data.length; i < len; i++) {
          response.data[i].value = response.data[i].hosname
        }
        cb(response.data)
      })
    },

    // 在下拉框选择某个内容，执行下面方法，跳转到详情页面中
    handleSelect(item) {
      window.location.href = '/hospital/' + item.hoscode
    },

    // 点击某个医院的名称，跳转到详情页面中
    show(hoscode) {
      window.location.href = '/hospital/' + hoscode
    }
  }

}
</script>
<style scoped>
.demo-directory { margin:18px 0 40px; padding:28px; background:linear-gradient(135deg,#f1f8ff,#f8fcff); border:1px solid #dfecfa; border-radius:14px; }
.demo-directory-heading { display:flex; justify-content:space-between; align-items:center; gap:24px; }
.demo-eyebrow { color:#2776bd; font-size:13px; font-weight:600; }
.demo-directory h2 { margin:10px 0; color:#24405c; font-size:24px; }
.demo-directory-heading p { color:#6c7f93; font-size:14px; line-height:1.8; }
.demo-primary-link { flex-shrink:0; padding:12px 18px; border-radius:6px; background:#409eff; color:#fff; }
.demo-department-grid,.demo-doctor-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px; margin-top:22px; }
.demo-department-card,.demo-doctor-card { display:block; padding:18px; background:white; border:1px solid #e4edf7; border-radius:9px; text-decoration:none; transition:border-color .2s; }
.demo-department-card:hover,.demo-doctor-card:hover { border-color:#69aef5; }
.demo-department-card strong { display:block; color:#335d88; font-size:16px; }
.demo-department-card span { display:block; margin:10px 0; color:#687a8c; line-height:1.7; font-size:13px; }
.demo-department-card small { color:#8c9db0; font-size:12px; }
.demo-doctors-heading { display:flex; align-items:center; justify-content:space-between; margin-top:28px; color:#34536f; }
.demo-doctors-heading h3 { margin:0; font-size:18px; }
.demo-doctors-heading span { color:#7d90a4; font-size:13px; }
.demo-doctor-grid { margin-top:14px; }
.demo-doctor-card { display:flex; gap:12px; }
.demo-doctor-avatar { flex-shrink:0; display:flex; align-items:center; justify-content:center; width:42px; height:42px; border-radius:50%; background:#eaf4ff; color:#4b91cf; font-size:20px; }
.demo-doctor-card strong { color:#34536f; font-size:14px; }
.demo-doctor-card small { display:block; margin-top:6px; color:#8495a6; font-size:12px; }
.demo-doctor-card p { color:#75879a; line-height:1.7; font-size:12px; margin:10px 0; }
.demo-doctor-card span { color:#409eff; font-size:12px; }
.demo-steps { margin-top:24px; padding-top:18px; border-top:1px solid #dfecfa; color:#667f96; font-size:13px; line-height:1.8; }
@media(max-width:800px) { .demo-department-grid,.demo-doctor-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } .demo-directory-heading { flex-wrap:wrap; } }
</style>

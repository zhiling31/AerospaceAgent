<template>
  <div id="app">
    <el-container style="height: 100vh">
      <!-- 侧边栏 -->
      <el-aside width="250px" style="background-color: #304156">
        <div style="padding: 20px; text-align: center;">
          <img src="http://localhost:8001/static/Rocket.png" alt="Logo" style="width: 80px; height: 80px;" />
          <h3 style="color: white; margin: 10px 0;">航天风险管理系统</h3>
        </div>
      </el-aside>

      <!-- 主内容区 -->
      <el-main style="padding: 20px; background-color: #f5f5f5;">
        <!-- 右侧显示Rocket.png图片 -->
        <div style="position: fixed; top: 20px; right: 20px; z-index: 1000;">
          <img src="http://localhost:8001/static/Rocket.png" alt="航天风险管理系统" style="width: 100px; height: 100px;" />
        </div>
        
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
</style>

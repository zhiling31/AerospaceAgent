const { createServer } = require('vite');
const vue = require('@vitejs/plugin-vue');

async function startServer() {
  try {
    console.log('正在创建Vite服务器...');
    
    const server = await createServer({
      plugins: [vue()],
      server: {
        port: 3000,
        host: '0.0.0.0'
      }
    });
    
    console.log('正在启动服务器...');
    await server.listen();
    
    console.log('✅ 服务器启动成功！');
    console.log('🌐 访问地址: http://localhost:3000');
    
    server.printUrls();
    
  } catch (error) {
    console.error('❌ 服务器启动失败:');
    console.error(error.message);
    console.error(error.stack);
  }
}

startServer();

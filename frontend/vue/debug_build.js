const { build } = require('vite');
const vue = require('@vitejs/plugin-vue');

async function debugBuild() {
  try {
    console.log('开始构建...');
    
    const result = await build({
      plugins: [vue()],
      build: {
        outDir: 'dist',
        assetsDir: 'assets',
        rollupOptions: {
          output: {
            manualChunks: undefined,
          },
        },
      },
      logLevel: 'info'
    });
    
    console.log('构建成功！');
    console.log(result);
  } catch (error) {
    console.error('构建失败：');
    console.error(error.message);
    console.error(error.stack);
  }
}

debugBuild();
